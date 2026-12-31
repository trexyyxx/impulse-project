# backend/core/runner.py
import time
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Iterable

from core.case import Case
from plugins import get_plugin


class Runner:
    def __init__(self, case: Case, parallel: int = 3, timeout: int = 30,
                 retries: int = 2, use_tor: bool = True):
        self.case = case
        self.parallel = max(1, parallel)
        self.timeout = timeout
        self.retries = retries
        self.use_tor = use_tor

    def run_one(self, plugin_name: str, query: str, browser=None) -> dict:
        cls = get_plugin(plugin_name)
        if cls is None:
            return {"plugin": plugin_name, "ok": False, "error": "не найден", "count": 0}

        plugin = cls(self.case, browser=browser)
        plugin.timeout = self.timeout
        plugin.retries = self.retries

        result = {"plugin": plugin_name, "ok": False, "count": 0, "error": None}
        findings = None

        try:
            findings = self._call_with_timeout(plugin, query)
        except Exception as e:
            result["error"] = str(e)
            return result

        # Записываем находки отдельно: даже если запись упадёт,
        # мы уже знаем, что плагин отработал и сколько нашёл.
        count = len(findings) if isinstance(findings, list) else 0
        try:
            if findings:
                self.case.append_findings(findings)
            result["ok"] = True
            result["count"] = count
        except Exception as e:
            result["error"] = f"ошибка записи: {e}"
            result["count"] = count  # находки-то были, просто не записались

        return result

    def _call_with_timeout(self, plugin, query):
        box = {"value": None, "error": None}

        def target():
            try:
                box["value"] = plugin.run_guarded(query)
            except Exception as e:
                box["error"] = e

        t = threading.Thread(target=target, daemon=True)
        t.start()
        t.join(plugin.timeout + plugin.retries * 5)
        if t.is_alive():
            raise TimeoutError(f"{plugin.name}: превышен таймаут {plugin.timeout}s")
        if box["error"]:
            raise box["error"]
        return box["value"]

    def run_many(self, plugin_names: Iterable[str], query: str,
                 browser=None, allow_experimental: bool = False) -> list[dict]:
        names = list(plugin_names)
        results = []
        with ThreadPoolExecutor(max_workers=self.parallel) as pool:
            futures = {pool.submit(self.run_one, n, query, browser): n for n in names}
            for fut in as_completed(futures):
                name = futures[fut]
                try:
                    results.append(fut.result())
                except Exception as e:
                    results.append({"plugin": name, "ok": False, "error": str(e), "count": 0})
        return results