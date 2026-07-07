"""LLMEngine — DeepSeek API with self-debug loop."""

import re
import traceback


from openai import OpenAI

from .prompts import PromptStore


class LLMEngine:
    """Encapsulates all LLM interactions via DeepSeek API.

    Usage:
        engine = LLMEngine(api_key, prompt_store)
        steps = engine.decompose(query)
        code = engine.generate_step(query, constraints, step_desc, prev_code)
    """

    def __init__(
        self,
        api_key: str,
        prompt_store: PromptStore,
        model: str = "deepseek-v4-flash",
        max_tokens: int = 4000,
        temperature: float = 0.0,
        thinking: bool = False,
    ):
        self.client = OpenAI(api_key=api_key, base_url="https://api.deepseek.com/v1")
        self.prompts = prompt_store
        self.model = model
        self.temperature = temperature
        self.thinking = thinking
        self.max_tokens = max_tokens * 3 if thinking else max_tokens
        self.debug_limit = 3

    # ── Low-level call ─────────────────────────────────────────────────
    def _call(self, system: str, user: str) -> tuple[str, str, str]:
        """Returns (response, user_prompt, reasoning). Thread-safe — no shared state."""
        resp = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            temperature=self.temperature,
            max_tokens=self.max_tokens,
            extra_body={"thinking": {"type": "enabled" if self.thinking else "disabled"}},
        )
        response = resp.choices[0].message.content or ""
        reasoning = getattr(
            resp.choices[0].message, "reasoning_content", "") or ""
        if not response and self.thinking:
            response = reasoning
        return response, user, reasoning

    # ── CoT decomposition ──────────────────────────────────────────────
    # CoT 需要修改一下
    def decompose(self, query: str) -> tuple[list[str], str, str, str]:
        response, prompt, reasoning = self._call(
            "", self.prompts.cot_summary(query))
        steps = re.split(r"Step \d+: ", response)
        return [s.strip() for s in steps if s.strip()][:3], prompt, response, reasoning

    # ── Step code generation ───────────────────────────────────────────
    def generate_step(self, query: str, constraints: str, step_desc: str,
                      previous_code: str = "None"
                      ) -> tuple[str, str, str, str]:
        prompt_str = self.prompts.cot_code(
            query, constraints, step_desc, previous_code, thinking=self.thinking)
        response, prompt, reasoning = self._call("", prompt_str)
        return self._extract_code(response), prompt, response, reasoning

    def generate(self, query: str, constraints: str, output_type: str = "text",
                 recon_result: str = ""
                 ) -> tuple[str, str, str, str]:
        system, user = self.prompts.generate_system_user(
            query, constraints, output_type, thinking=self.thinking,
            recon_result=recon_result)
        response, prompt, reasoning = self._call(system, user)
        return self._extract_code(response), prompt, response, reasoning

    def recon(self, query: str, constraints: str
              ) -> tuple[str, str, str, str]:
        """Generate reconnaissance code. Returns (code, prompt, response, reasoning)."""
        system, user = self.prompts.recon_system_user(query, constraints)
        response, prompt, reasoning = self._call(system, user)
        return self._extract_code(response), prompt, response, reasoning

    # ── Self-debug ─────────────────────────────────────────────────────
    def self_debug(self, query: str, constraints: str, code: str,
                   error: str) -> tuple[str, str, str, str]:
        system, user = self.prompts.self_debug(
            query, constraints, code, error, thinking=self.thinking)
        response, prompt, reasoning = self._call(system, user)
        return self._extract_code(response), prompt, response, reasoning

    # ── Helpers ────────────────────────────────────────────────────────
    @staticmethod
    def _extract_code(text: str) -> str:
        fence_start = text.find("```python")
        if fence_start != -1:
            fence_start = text.find("\n", fence_start) + 1
            fence_end = text.find("```", fence_start)
            if fence_end != -1:
                text = text[fence_start:fence_end]
        if text.startswith("Answer:"):
            text = text[text.find("\n") + 1:]
        start = text.find("def process_graph")
        if start == -1:
            return text.strip()
        code = text[start:]
        code = code.rstrip()
        if code.endswith("```"):
            code = code[:-3].rstrip()
        return code

    @staticmethod
    def parse_execution_error() -> str:
        return traceback.format_exc()
