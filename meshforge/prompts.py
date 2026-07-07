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

    @staticmethod
    def _think(thinking: bool) -> str:
        if not thinking:
            return ""
        return (
            "Before writing code, reason through these steps internally:\n\n"
            "1. **Understand the query** — what is the goal, "
            "what output type is expected?\n\n"
            "2. **Check constraints** — which rules apply to this query?\n\n"
            "3. **Plan the algorithm** — choose the simplest, most direct "
            "approach that works. Prefer straightforward checks over "
            "complex heuristics.\n\n"
            "4. **Self-check** — does the code respect all constraints? "
            "Handle edge cases? Match the output format exactly?\n"
            "   If you find an issue, go back to step 3 and revise.\n\n"
            "Complete all reasoning internally. "
            "Your final answer must contain **only** the Python code "
            "in the specified format — no reasoning, no explanations, "
            "no extra text.\n\n"
        )

    def cot_summary(self, query: str) -> str:
        return self._fill("cot_summary", query=query)

    def generate(self, query: str, constraints: str, output_type: str = "text",
                 thinking: bool = False) -> str:
        return self._fill("generate", query=query, constraints=constraints,
                          output_type=output_type,
                          thinking_instruction=self._think(thinking))

    def generate_system_user(self, query: str, constraints: str,
                             output_type: str = "text",
                             thinking: bool = False,
                             recon_result: str = "") -> tuple[str, str]:
        """Return (system_prompt, user_prompt) for split system/user mode."""
        system = self._fill("generate_system",
                            thinking_instruction=self._think(thinking))
        user = self._fill("generate_user",
                          query=query,
                          constraints=constraints,
                          output_type=output_type,
                          recon_result=recon_result)
        return system, user

    def recon_system_user(self, query: str, constraints: str
                          ) -> tuple[str, str]:
        """Return (system_prompt, user_prompt) for reconnaissance mode."""
        system = self._fill("recon_system", thinking_instruction="")
        user = self._fill("recon_user", query=query, constraints=constraints)
        return system, user

    def cot_code(self, query: str, constraints: str, step: str,
                 previous_code: str = "None", thinking: bool = False) -> str:
        return self._fill("cot_code", query=query, constraints=constraints,
                          step=step, previous_code=previous_code,
                          thinking_instruction=self._think(thinking))

    def self_debug(self, query: str, constraints: str, code: str,
                   error: str, thinking: bool = False) -> tuple[str, str]:
        """Return (system_prompt, user_prompt) for self-debug mode."""
        system = self._fill("self_debug_system",
                            thinking_instruction=self._think(thinking))
        user = self._fill("self_debug_user",
                          query=query, constraints=constraints,
                          code=code, error=error)
        return system, user
