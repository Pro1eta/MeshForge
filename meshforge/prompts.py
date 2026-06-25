"""Prompt templates — loaded from individual .txt files in config/prompts/."""

from pathlib import Path


class PromptStore:
    """Loads and formats prompt templates from config/prompts/*.txt.

    Each .txt file is a Python format string with placeholders like {query}.
    """

    def __init__(self, prompt_dir: Path):
        self._templates = {}
        for f in prompt_dir.iterdir():
            if f.suffix == ".txt":
                self._templates[f.stem] = f.read_text()

    def cot_summary(self, query: str) -> str:
        return self._templates["cot_summary"].format(query=query)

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
