"""Prompt templates — loaded from .md files in config/prompts/."""

from pathlib import Path


class PromptStore:
    """Loads and formats prompt templates from config/prompts/*.md.

    Each .md file is a Python format string with placeholders like {query}.
    """

    def __init__(self, prompt_dir: Path):
        self._templates = {}
        for f in prompt_dir.iterdir():
            if f.suffix == ".md":
                self._templates[f.stem] = f.read_text()

    def cot_summary(self, query: str) -> str:
        return self._templates["cot_summary"].format(query=query)

    def generate(self, query: str, constraints: str) -> str:
        return self._templates["generate"].format(query=query, constraints=constraints)

    def cot_code(self, query: str, constraints: str, step: str,
                 previous_code: str = "None") -> str:
        return self._templates["cot_code"].format(
            query=query, constraints=constraints,
            step=step, previous_code=previous_code,
        )

    def self_debug(self, query: str, constraints: str, code: str,
                   error: str) -> str:
        return self._templates["self_debug"].format(
            query=query, constraints=constraints, code=code, error=error,
        )
