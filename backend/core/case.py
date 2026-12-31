# backend/core/case.py
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
import threading
from core.config import PROJECTS_DIR

class CaseError(Exception):
    pass

class Case:
    def __init__(self, name: str, create: bool = False):
        self.name = self._sanitize(name)
        self.path = PROJECTS_DIR / self.name
        self._lock = threading.RLock()
        self.manifest_path = self.path / "manifest.json"
        self.findings_jsonl = self.path / "findings.jsonl"
        self.journal_path = self.path / "journal.log"

        if create:
            self._create()
        else:
            self._load()

    def _sanitize(self, name: str) -> str:
        safe = "".join(c for c in name if c.isalnum() or c in ("-", "_", ".")).strip("._")
        if not safe:
            raise CaseError("Недопустимое имя кейса")
        return safe

    def _create(self):
        if self.path.exists():
            raise CaseError(f"Кейс уже существует: {self.path}")
        self.path.mkdir(parents=True)
        self.manifest_path.write_text(json.dumps({"name": self.name, "created": str(datetime.now())}), encoding="utf-8")
        self.findings_jsonl.touch()
        self.journal_path.touch()
        self.log("case", "created", {"path": str(self.path)})

    def _load(self):
        if not self.path.exists():
            raise CaseError(f"Кейс не найден: {self.path}")

    def append_findings(self, findings: list[dict]):
        if not findings:
            return
        with self._lock:
            with open(self.findings_jsonl, "a", encoding="utf-8") as f:
                for f_item in findings:
                    if "id" not in f_item:
                        f_item["id"] = str(uuid.uuid4())
                    if "timestamp" not in f_item:
                        f_item["timestamp"] = datetime.now(timezone.utc).isoformat()
                    f.write(json.dumps(f_item, ensure_ascii=False) + "\n")

    def get_findings(self) -> list[dict]:
        findings = []
        if self.findings_jsonl.exists():
            with open(self.findings_jsonl, "r", encoding="utf-8") as f:
                for line in f:
                    if line.strip():
                        findings.append(json.loads(line))
        return findings

    def log(self, plugin: str, action: str, details: dict = None):
        entry = {"ts": str(datetime.now()), "plugin": plugin, "action": action, "details": details or {}}
        with self._lock:
            with open(self.journal_path, "a", encoding="utf-8") as f:
                f.write(json.dumps(entry, ensure_ascii=False) + "\n")

    @staticmethod
    def list_cases() -> list[str]:
        if not PROJECTS_DIR.exists():
            return []
        return [d.name for d in PROJECTS_DIR.iterdir() if d.is_dir()]