"""ExperimentRunner — compose MeshAgent pipeline from individual features."""

import json
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any, Optional

import networkx as nx
import numpy as np
from networkx.readwrite import json_graph

from .graph import GraphManager
from .constraints import ConstraintStore
from .llm import LLMEngine
from .verifier import Verifier
from .logger import ExperimentLogger, QueryLogger


class ExperimentRunner:
    """Orchestrates constraint-guided LLM code generation.

    All features are independently configurable — no hardcoded stages.

    Usage:
        runner = ExperimentRunner(
            name="my-experiment",
            graph=graph_manager,
            store=constraint_store,
            engine=llm_engine,
            golden_answers=Path("data/malt/golden_answers.json"),
            validators_dir=Path("data/malt/validators"),
            constraint_mode="search", top_k=13,
            cot=True, verifier=True,
            exec_debug_loops=3, verifier_debug_loops=1,
        )
        runner.run(queries, rounds=2)
    """

    def __init__(
        self,
        name: str,
        graph: GraphManager,
        store: ConstraintStore,
        engine: LLMEngine,
        golden_dir: Path,
        validators_dir: Path,
        *,
        constraint_mode: str = "search",
        top_k: int = 13,
        cot: bool = False,
        verifier: bool = False,
        exec_debug_loops: int = 0,
        verifier_debug_loops: int = 0,
        shared_debug_loops: int | None = None,
        output_dir: Optional[Path] = None,
        workers: int = 40,
        exec_timeout: int | None = None,
        enable_recon: bool = False,
    ):
        self.name = name
        self.graph = graph
        self.store = store
        self.engine = engine

        # ── Feature flags ────────────────────────────────────────────
        self.constraint_mode = constraint_mode
        self.top_k = top_k
        self.use_cot = cot
        self.use_verifier = verifier
        self.shared_debug_loops = shared_debug_loops
        self.exec_debug_loops = exec_debug_loops
        self.verifier_debug_loops = verifier_debug_loops
        self.exec_timeout = exec_timeout
        self.enable_recon = enable_recon

        # ── Task config ──────────────────────────────────────────────
        self.golden_dir = golden_dir
        golden_index = json.loads((golden_dir / "index.json").read_text())
        self._golden_map: dict[str, str] = golden_index
        self.validators_dir = validators_dir

        # ── Constraint cache (for "all" mode) ────────────────────────
        self._all_constraints: str | None = None

        # ── Output ───────────────────────────────────────────────────
        self.output_dir = output_dir or Path("logs")
        self.logger = ExperimentLogger(name, self.output_dir)
        self.workers = workers

    # ── Constraint resolution ────────────────────────────────────────
    def _get_constraints(self, query: str) -> str:
        if self.constraint_mode == "all":
            return self.store.get_all()
        else:
            return self.store.search(query, top_k=self.top_k)

    # ── Helpers ──────────────────────────────────────────────────────
    @staticmethod
    def _exec_ns():
        """Build the namespace for exec/eval — includes nx, np, json for golden answers."""
        import json as _json
        return {"__builtins__": __builtins__, "nx": nx, "np": np, "json": _json}

    @staticmethod
    def _safe_exec(code: str, ns: dict, timeout: int | None = None):
        """Compile-check then exec. When timeout is set, runs in daemon thread with limit."""
        try:
            compile(code, "<string>", "exec")
        except SyntaxError as e:
            raise SyntaxError(f"Syntax error in generated code: {e}") from e

        if timeout is None:
            exec(code, ns)
            return

        error: list = [None]
        done = threading.Event()

        def _run():
            try:
                exec(code, ns)
            except Exception as e:
                error[0] = e
            done.set()

        t = threading.Thread(target=_run, daemon=True)
        t.start()
        if not done.wait(timeout=timeout):
            raise TimeoutError(
                f"Code execution timed out after {timeout}s")
        if error[0] is not None:
            raise error[0]

    @staticmethod
    def _compare_outputs(llm_ret: Any, gt_ret: Any) -> bool:
        if llm_ret is None:
            return False
        try:
            if isinstance(llm_ret, str): llm_ret = json.loads(llm_ret)
            if isinstance(gt_ret, str):  gt_ret = json.loads(gt_ret)
        except (json.JSONDecodeError, TypeError):
            return str(llm_ret) == str(gt_ret)

        if not isinstance(llm_ret, dict) or not isinstance(gt_ret, dict):
            return json.dumps(llm_ret, sort_keys=True) == json.dumps(gt_ret, sort_keys=True)

        if llm_ret.get("type") != gt_ret.get("type"):
            return False

        t = llm_ret["type"]
        if t == "graph":
            g1 = llm_ret["data"]
            g2 = gt_ret["data"]
            if isinstance(g1, nx.Graph): g1 = json_graph.node_link_data(g1)
            if isinstance(g2, nx.Graph): g2 = json_graph.node_link_data(g2)
            return json.dumps(g1, sort_keys=True) == json.dumps(g2, sort_keys=True)
        if t == "text":
            llm_data = str(llm_ret.get("data", ""))
            gt_data = str(gt_ret.get("data", ""))
            try:
                return abs(float(llm_data) - float(gt_data)) < 1e-6
            except (ValueError, TypeError):
                return llm_data == gt_data
        if t == "float":
            return abs(float(llm_ret.get("data", 0)) - float(gt_ret.get("data", 0))) < 1e-6
        if t == "list":
            return sorted(json.dumps(x, sort_keys=True) for x in llm_ret.get("data", [])) == \
                   sorted(json.dumps(x, sort_keys=True) for x in gt_ret.get("data", []))
        if t == "table":
            ld = llm_ret.get("data", [])
            gd = gt_ret.get("data", [])
            if not ld or not gd:
                return ld == gd
            # Header row must match exactly (order-sensitive)
            if ld[0] != gd[0]:
                return False
            # Data rows order-insensitive
            return sorted(json.dumps(row, sort_keys=True) for row in ld[1:]) == \
                   sorted(json.dumps(row, sort_keys=True) for row in gd[1:])
        return False

    def _make_verifier(self) -> Verifier:
        return Verifier(self.store.get_constraints(), self.validators_dir)

    @staticmethod
    def _extract_graph(ret: Any) -> Optional[nx.DiGraph]:
        if not isinstance(ret, dict) or ret.get("type") != "graph":
            return None
        data = ret["data"]
        if isinstance(data, nx.Graph):
            return data
        if isinstance(data, dict):
            try: return json_graph.node_link_graph(data)
            except Exception: return None
        return None

    # ── Core pipeline ────────────────────────────────────────────────
    def _log_llm(self, ql: QueryLogger, rtype: str, prompt: str,
                  response: str, reasoning: str = "",
                  code: str = "", err_type: str = "", err_text: str = ""):
        ql.log_llm_call(
            rtype, prompt, response,
            code=code, error_type=err_type, error_text=err_text,
            reasoning=reasoning,
        )

    def _log_exec(self, ql: QueryLogger, code: str, error: str):
        ql.log_exec_error(code, error)

    def _run_single_query(self, ql: QueryLogger, query: str,
                          golden_code: str, query_id: str = "?",
                          output_type: str = "text") -> dict:
        result = {
            "query": query, "passed": False,
            "is_run_error": False, "is_verifier_failure": False,
            "exec_debug_count": 0, "verifier_debug_count": 0,
        }

        constraints = self._get_constraints(query)
        code = ""
        ns = self._exec_ns()
        # 避免污染
        G = self.graph.graph.copy()
        ns["G"] = G

        pool = self.shared_debug_loops
        remaining_exec = self.exec_debug_loops
        remaining_verifier = self.verifier_debug_loops

        def can_debug_exec() -> bool:
            """Try to consume 1 from exec debug budget. Returns True if available."""
            nonlocal pool, remaining_exec
            if pool is not None:
                if pool <= 0:
                    return False
                pool -= 1
                return True
            if remaining_exec <= 0:
                return False
            remaining_exec -= 1
            return True

        def can_debug_verifier() -> bool:
            """Try to consume 1 from verifier debug budget. Returns True if available."""
            nonlocal pool, remaining_verifier
            if pool is not None:
                if pool <= 0:
                    return False
                pool -= 1
                return True
            if remaining_verifier <= 0:
                return False
            remaining_verifier -= 1
            return True

        # ── Reconnaissance ───────────────────────────────────────────
        recon_result = ""
        if self.enable_recon:
            try:
                recon_code, recon_prompt, recon_resp, recon_reasoning = \
                    self.engine.recon(query, constraints)
                self._log_llm(ql, "recon", recon_prompt, recon_resp,
                              recon_reasoning, code=recon_code)
                ns["G"] = self.graph.graph.copy()
                self._safe_exec(recon_code, ns, timeout=180)
                recon_ret = eval("process_graph(G)", ns)
                if isinstance(recon_ret, dict) and recon_ret.get("type") == "text":
                    recon_text = str(recon_ret.get("data", "")).strip()
                    if recon_text:
                        recon_result = (
                            "## Reconnaissance\n\n"
                            "The following is factual information about the graph, "
                            "collected before writing the solution:\n\n"
                            f"{recon_text}\n\n"
                        )
            except Exception:
                pass  # recon failed — proceed without it

        # ── Generation ──────────────────────────────────────────────
        if self.use_cot:
            steps, prompt, response, reasoning = self.engine.decompose(query)
            self._log_llm(ql, "decompose", prompt, response, reasoning)
            for step_desc in steps:
                code, prompt, response, reasoning = self.engine.generate_step(
                    query, constraints, step_desc, code)
                self._log_llm(ql, "generate", prompt, response, reasoning, code=code)

                try:
                    self._safe_exec(code, ns, timeout=self.exec_timeout)
                    step_ret = eval("process_graph(G)", ns)
                except Exception:
                    err_text = LLMEngine.parse_execution_error()
                    self._log_exec(ql, code, err_text)
                    while can_debug_exec():
                        code, prompt, response, reasoning = self.engine.self_debug(
                            query, constraints, code, err_text)
                        result["exec_debug_count"] += 1
                        self._log_llm(ql, "self_debug", prompt, response, reasoning,
                                      code=code, err_text=err_text)
                        ns["G"] = self.graph.graph.copy()
                        try:
                            self._safe_exec(code, ns, timeout=self.exec_timeout)
                            step_ret = eval("process_graph(G)", ns)
                            break  # success, exit debug loop
                        except Exception:
                            err_text = LLMEngine.parse_execution_error()
                            self._log_exec(ql, code, err_text)
                    else:
                        result["is_run_error"] = True
                        return result
        

                if self.use_verifier and step_ret is not None:
                    g = self._extract_graph(step_ret)
                    lst = step_ret.get("data") if isinstance(step_ret, dict) else None
                    v = self._make_verifier()
                    ok, err = v.evaluate(graph=g, output_list=lst)
                    ql.log_verifier(ok, err)
                    if not ok:
                        while can_debug_verifier():
                            more = self.store.search(str(err), top_k=2)
                            code, prompt, response, reasoning = self.engine.self_debug(
                                query, constraints + " " + more, code,
                                str(err))
                            result["verifier_debug_count"] += 1
                            self._log_llm(ql, "self_debug", prompt, response, reasoning,
                                          code=code, err_text=str(err))
                            ns["G"] = self.graph.graph.copy()
                            try:
                                self._safe_exec(code, ns, timeout=self.exec_timeout)
                                step_ret = eval("process_graph(G)", ns)
                            except Exception as e:
                                exec_err = f"{type(e).__name__}: {e}"
                                self._log_exec(ql, code, exec_err)
                                while can_debug_exec():
                                    code, prompt, response, reasoning = self.engine.self_debug(
                                        query, constraints, code, exec_err)
                                    result["exec_debug_count"] += 1
                                    self._log_llm(ql, "self_debug", prompt, response, reasoning,
                                                  code=code, err_text=exec_err)
                                    ns["G"] = self.graph.graph.copy()
                                    try:
                                        self._safe_exec(code, ns, timeout=self.exec_timeout)
                                        step_ret = eval("process_graph(G)", ns)
                                        break
                                    except Exception as e2:
                                        exec_err = f"{type(e2).__name__}: {e2}"
                                        self._log_exec(ql, code, exec_err)
                                else:
                                    result["is_run_error"] = True
                                    return result
                            g = self._extract_graph(step_ret)
                            lst = (step_ret.get("data")
                                   if isinstance(step_ret, dict) else None)
                            v = self._make_verifier()
                            ok, err = v.evaluate(graph=g, output_list=lst)
                            ql.log_verifier(ok, err)
                            if ok:
                                break
        else:
            code, prompt, response, reasoning = self.engine.generate(
                query, constraints, output_type, recon_result=recon_result)
            self._log_llm(ql, "generate", prompt, response, reasoning, code=code)

        # ── Final execution ──────────────────────────────────────────
        try:
            self._safe_exec(code, ns, timeout=self.exec_timeout)
            ret = eval("process_graph(G)", ns)
        except Exception:
            err_text = LLMEngine.parse_execution_error()
            self._log_exec(ql, code, err_text)
            while can_debug_exec():
                code, prompt, response, reasoning = self.engine.self_debug(
                    query, constraints, code, err_text)
                result["exec_debug_count"] += 1
                self._log_llm(ql, "self_debug", prompt, response, reasoning,
                              code=code, err_text=err_text)
                ns["G"] = self.graph.graph.copy()
                try:
                    self._safe_exec(code, ns, timeout=self.exec_timeout)
                    ret = eval("process_graph(G)", ns)
                    break  # success
                except Exception:
                    err_text = LLMEngine.parse_execution_error()
                    self._log_exec(ql, code, err_text)
            else:
                result["is_run_error"] = True
                return result

        # ── Final verifier ───────────────────────────────────────────
        if self.use_verifier and ret is not None:
            g = self._extract_graph(ret)
            lst = (ret.get("data")
                   if isinstance(ret, dict)
                   and ret["type"] in ("list", "table") else None)
            v = self._make_verifier()
            ok, err = v.evaluate(graph=g, output_list=lst)
            ql.log_verifier(ok, err)
            if not ok:
                while can_debug_verifier():
                    more = self.store.search(str(err), top_k=2)
                    code, prompt, response, reasoning = self.engine.self_debug(
                        query, constraints + " " + more, code, str(err))
                    result["verifier_debug_count"] += 1
                    self._log_llm(ql, "self_debug", prompt, response, reasoning,
                                  code=code, err_text=str(err))
                    ns["G"] = self.graph.graph.copy()
                    try:
                        self._safe_exec(code, ns, timeout=self.exec_timeout)
                        ret = eval("process_graph(G)", ns)
                    except Exception as e:
                        exec_err = f"{type(e).__name__}: {e}"
                        self._log_exec(ql, code, exec_err)
                        while can_debug_exec():
                            code, prompt, response, reasoning = self.engine.self_debug(
                                query, constraints, code, exec_err)
                            result["exec_debug_count"] += 1
                            self._log_llm(ql, "self_debug", prompt, response, reasoning,
                                          code=code, err_text=exec_err)
                            ns["G"] = self.graph.graph.copy()
                            try:
                                self._safe_exec(code, ns, timeout=self.exec_timeout)
                                ret = eval("process_graph(G)", ns)
                                break
                            except Exception as e2:
                                exec_err = f"{type(e2).__name__}: {e2}"
                                self._log_exec(ql, code, exec_err)
                        else:
                            result["is_run_error"] = True
                            return result
                    g = self._extract_graph(ret)
                    lst = (ret.get("data")
                           if isinstance(ret, dict)
                           and ret["type"] in ("list", "table") else None)
                    v = self._make_verifier()
                    ok, err = v.evaluate(graph=g, output_list=lst)
                    ql.log_verifier(ok, err)
                    if ok:
                        break
                else:
                    result["is_verifier_failure"] = True
                    return result

        # ── Compare ──────────────────────────────────────────────────
        ns["G"] = self.graph.graph.copy()
        exec(golden_code, ns)
        gt_ret = eval("ground_truth_process_graph(G)", ns)
        result["passed"] = self._compare_outputs(ret, gt_ret)
        ql.log_compare(result["passed"], ret, gt_ret)
        return result

    # ── Batch run ────────────────────────────────────────────────────
    def run(self, queries: list[dict], rounds: int = 1):
        items = []
        for entry in queries:
            q_text = entry["query"]
            q_id = entry.get("id", "?")
            q_type = entry.get("type", "text")
            filename = self._golden_map.get(q_text)
            if filename is None:
                print(f"  [SKIP] {q_id} — no golden answer")
                continue
            golden_code = (self.golden_dir / filename).read_text()
            for r in range(rounds):
                items.append((q_id, q_text, golden_code, q_type, r + 1))

        lock = threading.Lock()
        total = [0]
        passed = [0]

        def run_one(q_id, q_text, golden_code, q_type, rnd):
            ql = self.logger.query_logger(q_id, rnd)
            result = self._run_single_query(ql, q_text, golden_code,
                                            query_id=q_id, output_type=q_type)
            status = "PASS" if result["passed"] else (
                "RUN_ERR" if result["is_run_error"] else "MISMATCH")
            result["query_id"] = q_id
            result["round"] = rnd
            with lock:
                total[0] += 1
                if result["passed"]:
                    passed[0] += 1
                print(f"  [{status}] ({rnd}/{rounds}) {q_id}: {q_text[:70]}...")
                self.logger.log_summary(result)

        with ThreadPoolExecutor(max_workers=self.workers) as executor:
            futures = [executor.submit(run_one, *item) for item in items]
            for f in as_completed(futures):
                f.result()  # propagate any exception

        print(f"\n  Accuracy: {passed[0]}/{total[0]} = "
              f"{100*passed[0]/total[0]:.1f}%" if total[0] else "\n  No queries run.")
