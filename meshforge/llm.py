"""LLMEngine — DeepSeek API with self-debug loop."""

import re
import traceback
from typing import Optional, Tuple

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
        self.last_prompt: str = ""
        self.last_response: str = ""

    # ── Low-level call ─────────────────────────────────────────────────
    def _call(self, system: str, user: str) -> str:
        self.last_prompt = user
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
        self.last_response = resp.choices[0].message.content or ""
        if not self.last_response and self.thinking:
            reasoning = getattr(resp.choices[0].message, "reasoning_content", "")
            self.last_response = reasoning or ""
        return self.last_response

    # ── CoT decomposition ──────────────────────────────────────────────
    # CoT 需要修改一下
    def decompose(self, query: str) -> list[str]:
        response = self._call("", self.prompts.cot_summary(query))
        steps = re.split(r"Step \d+: ", response)
        return [s.strip() for s in steps if s.strip()][:3]

    # ── Step code generation ───────────────────────────────────────────
    def generate_step(self, query: str, constraints: str, step_desc: str,
                      previous_code: str = "None") -> str:
        prompt = self.prompts.cot_code(
            query, constraints, step_desc, previous_code, thinking=self.thinking)
        return self._extract_code(self._call("", prompt))

    def generate(self, query: str, constraints: str, output_type: str = "text") -> str:
        prompt = self.prompts.generate(query, constraints, output_type,
                                       thinking=self.thinking)
        return self._extract_code(self._call("", prompt))

    # ── Self-debug ─────────────────────────────────────────────────────
    def self_debug(self, query: str, constraints: str, code: str,
                   error: str, max_attempts: int | None = None
                   ) -> Tuple[Optional[str], int]:
        limit = max_attempts if max_attempts is not None else self.debug_limit
        for _ in range(limit):
            prompt = self.prompts.self_debug(query, constraints, code, error)
            code = self._extract_code(self._call("", prompt))
        return code, limit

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
