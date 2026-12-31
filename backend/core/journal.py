# backend/core/journal.py
import json

def read_journal(case, tail: int = 50) -> list[str]:
    if not case.journal_path.exists():
        return ["[Журнал пуст]"]
    with open(case.journal_path, "r", encoding="utf-8") as f:
        lines = f.readlines()
    return [line.strip() for line in lines[-tail:]]

def clear_journal(case):
    if case.journal_path.exists():
        case.journal_path.write_text("", encoding="utf-8")