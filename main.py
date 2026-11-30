import os
import re
from pathlib import Path
from dotenv import load_dotenv
from agents import DevTeamAgents


def extract_code_block(text: str) -> str:
    """Extract code inside ```python ... ``` or ``` ... ``` if present."""
    match = re.search(r"```(?:python)?\s*\n(.*?)```", text, re.DOTALL | re.IGNORECASE)
    if match:
        return match.group(1).strip() + "\n"
    return text.strip() + "\n"


def run_workflow(requirement: str, output_dir: str = "output") -> None:
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY is not set. Add it to your environment or .env file.")

    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    team = DevTeamAgents(api_key=api_key)

    print("[1/5] Project Planner analyzing requirement & creating plan...")
    plan = team.plan_project(requirement)

    print("[2/5] Python Developer generating modular code...")
    draft_code_raw = team.generate_code(requirement, plan)
    draft_code = extract_code_block(draft_code_raw)

    print("[3/5] QA Engineer generating unit tests & edge cases...")
    tests_raw = team.generate_tests(requirement, draft_code)
    tests_code = extract_code_block(tests_raw)

    print("[4/5] Code Reviewer auditing code and tests...")
    review = team.review_code(requirement, draft_code, tests_code)

    print("[5/5] Producing final code and development report...")
    final_code_raw, report = team.produce_final_deliverables(
        requirement=requirement,
        plan=plan,
        code=draft_code,
        tests=tests_code,
        review=review,
    )
    final_code = extract_code_block(final_code_raw)

    (out_path / "solution.py").write_text(final_code, encoding="utf-8")
    (out_path / "test_solution.py").write_text(tests_code, encoding="utf-8")
    (out_path / "development_report.md").write_text(report, encoding="utf-8")

    print("\nWorkflow complete! Artifacts saved:")
    print(f"  - {out_path / 'solution.py'}")
    print(f"  - {out_path / 'test_solution.py'}")
    print(f"  - {out_path / 'development_report.md'}")


if __name__ == "__main__":
    sample_requirement = (
        "Build a password strength checker in Python that validates length (minimum 8 characters), "
        "checks for uppercase, lowercase, digits, and special characters, rejects common weak "
        "passwords, returns a structured score (0-100), strength label (Weak, Medium, Strong), "
        "and actionable feedback messages, while raising clear errors on non-string or empty inputs."
    )
    run_workflow(sample_requirement)