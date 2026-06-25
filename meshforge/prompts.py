"""Prompt templates — loaded from .md files in config/prompts/."""

from pathlib import Path


class PromptStore:
    """Loads and formats prompt templates from config/prompts/*.md.

    Templates use {placeholder} syntax. Substitution is done via str.replace()
    rather than str.format() to avoid conflicts with literal braces in code
    examples.
    """

    def __init__(self, prompt_dir: Path):
        self._templates = {}
        for f in prompt_dir.iterdir():
            if f.suffix == ".md":
                self._templates[f.stem] = f.read_text()

    def _fill(self, name: str, **kwargs) -> str:
        text = self._templates[name]
        for key, val in kwargs.items():
            text = text.replace("{" + key + "}", str(val))
        return text

    def cot_summary(self, query: str) -> str:
        return self._fill("cot_summary", query=query)

    def generate(self, query: str, constraints: str, output_type: str = "text",
                 thinking: bool = False) -> str:
        thinking_instruction = (
            "**Important:** If you perform any internal reasoning or thinking, you must "
            "complete it before your final answer. Your final answer must contain **only** "
            "the Python code in the format specified below — no reasoning, no explanations, "
            "no extra text.\n\n"
        ) if thinking else ""
        return self._fill("generate", query=query, constraints=constraints,
                          output_type=output_type, thinking_instruction=thinking_instruction)

    def cot_code(self, query: str, constraints: str, step: str,
                 previous_code: str = "None") -> str:
        return self._fill("cot_code", query=query, constraints=constraints,
                          step=step, previous_code=previous_code)

    def self_debug(self, query: str, constraints: str, code: str,
                   error: str) -> str:
        return self._fill("self_debug", query=query, constraints=constraints,
                          code=code, error=error)
