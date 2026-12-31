# backend/plugins/base_plugin.py
import time
from abc import ABC, abstractmethod

class PluginError(Exception):
    pass

class BasePlugin(ABC):
    name: str = "base"
    description: str = ""
    category: str = "other"
    needs_browser: bool = False
    requires_keys: list[str] = []
    status: str = "stable"
    timeout: int = 30
    retries: int = 2

    def __init__(self, case, browser=None):
        self.case = case
        self.browser = browser

    @abstractmethod
    def run(self, query: str) -> list[dict]:
        raise NotImplementedError

    def validate_finding(self, finding: dict) -> bool:
        if not finding.get("data", {}).get("value"):
            return False
        if finding.get("confidence", 0) < 0.5:
            return False
        return True

    def run_guarded(self, query: str) -> list[dict]:
        self.case.log(self.name, "start", {"query": query})
        last_err = None
        for attempt in range(1, self.retries + 2):
            try:
                findings = self.run(query)
                if not isinstance(findings, list):
                    raise PluginError(f"{self.name}: run() должен вернуть список")
                
                clean = [f for f in findings if self.validate_finding(f)]
                self.case.log(self.name, "done", {"count": len(clean), "attempt": attempt})
                return clean
            except Exception as e:
                last_err = e
                self.case.log(self.name, "error", {"attempt": attempt, "error": str(e)})
                if attempt <= self.retries:
                    time.sleep(2 ** attempt)
        raise PluginError(f"{self.name}: {last_err}")