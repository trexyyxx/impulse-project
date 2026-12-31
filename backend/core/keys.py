# backend/core/keys.py
import json
from pathlib import Path

def load_keys(case) -> dict:
    if not case.keys_path.exists():
        return {}
    try:
        return json.loads(case.keys_path.read_text(encoding="utf-8"))
    except Exception:
        return {}

def save_keys(case, keys: dict):
    case.keys_path.write_text(json.dumps(keys, ensure_ascii=False, indent=2), encoding="utf-8")