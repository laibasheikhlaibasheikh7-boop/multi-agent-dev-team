from llm_client import generate_text

DEFAULT_AGENT_MODELS = [
    "gemini-3.6-flash",
    "gemini-3.1-flash-lite",
    "gemini-1.5-flash",
]


class DevTeamAgents:
    def __init__(
        self,
        api_key: str | None = None,
        models: list[str] | None = None,
    ) -> None:
        self.api_key = api_key
        self.models = models or DEFAULT_AGENT_MODELS

    def _ask(self, system_instruction: str, prompt: str, temperature: float = 0.7) -> str:
        text, _used_model = generate_text(
            prompt=prompt,
            system_instruction=system_instruction,
            models=self.models,
            temperature=temperature,
        )
        return text

    def plan_project(self, requirement: str) -> str:
        system_instruction = "You are a senior software architect. Create a concise, structured engineering plan."
        prompt = f"Create a clear implementation plan for:\n{requirement}"
        return self._ask(system_instruction, prompt, temperature=0.3)

    def generate_code(self, requirement: str, plan: str) -> str:
        system_instruction = "You are an experienced Python developer. Write clean, modular, well-typed code."
        prompt = (
            f"Requirement:\n{requirement}\n\n"
            f"Plan:\n{plan}\n\n"
            "Write the Python implementation cleanly."
        )
        return self._ask(system_instruction, prompt, temperature=0.15)

    def generate_tests(self, requirement: str, code: str) -> str:
        system_instruction = "You are a QA engineer. Write thorough pytest unit tests covering normal and edge cases."
        prompt = (
            f"Requirement:\n{requirement[:800]}\n\n"
            f"Code:\n{code[:2500]}\n\n"
            "Write comprehensive pytest unit tests."
        )
        return self._ask(system_instruction, prompt, temperature=0.2)

    def review_code(self, requirement: str, draft_code: str, tests_code: str) -> str:
        system_instruction = "You are a concise senior code reviewer. List key issues, edge cases, and improvements briefly."
        prompt = (
            f"Requirement:\n{requirement[:800]}\n\n"
            f"Code:\n{draft_code[:2500]}\n\n"
            f"Tests:\n{tests_code[:1500]}\n\n"
            "Provide a concise review summary."
        )
        return self._ask(system_instruction, prompt, temperature=0.2)

    def write_report(
        self,
        requirement: str,
        plan: str,
        code: str,
        tests: str,
        review: str,
    ) -> str:
        system_instruction = "You are a technical writer. Write a concise Markdown development report."
        prompt = (
            f"Requirement:\n{requirement[:600]}\n\n"
            f"Plan:\n{plan[:1000]}\n\n"
            f"Code:\n{code[:1500]}\n\n"
            f"Tests:\n{tests[:1200]}\n\n"
            f"Review:\n{review[:1200]}\n\n"
            "Write a clean Markdown summary report."
        )
        return self._ask(system_instruction, prompt, temperature=0.3)

    def produce_final_deliverables(
        self,
        requirement: str,
        plan: str,
        draft_code: str,
        tests_code: str,
        review: str,
    ) -> tuple[str, str]:
        system_instruction = (
            "You are a senior Python engineer and technical writer. "
            "Refine the code based on the review and produce a clean Markdown report."
        )
        prompt = (
            f"Requirement:\n{requirement[:800]}\n\n"
            f"Plan:\n{plan[:1000]}\n\n"
            f"Draft Code:\n{draft_code[:2500]}\n\n"
            f"Tests:\n{tests_code[:1500]}\n\n"
            f"Review:\n{review[:1500]}\n\n"
            "Return TWO clearly separated sections:\n"
            "=== FINAL_CODE ===\n"
            "<refined python code>\n"
            "=== REPORT ===\n"
            "<concise markdown development report>"
        )
        raw = self._ask(system_instruction, prompt, temperature=0.2)

        if "=== FINAL_CODE ===" in raw and "=== REPORT ===" in raw:
            after_code = raw.split("=== FINAL_CODE ===", 1)[1]
            final_code, report = after_code.split("=== REPORT ===", 1)
            return final_code.strip(), report.strip()

        report = self.write_report(requirement, plan, draft_code, tests_code, review)
        return draft_code, report