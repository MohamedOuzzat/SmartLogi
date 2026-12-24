from pathlib import Path

PROMPT_PATH = Path(__file__).parent / "system_prompt.txt"


def read_system_prompt() -> str:
    return PROMPT_PATH.read_text(encoding="utf-8")


SYSTEM_PROMPT = read_system_prompt()  