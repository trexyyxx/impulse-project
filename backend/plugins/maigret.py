# backend/plugins/maigret.py
import subprocess
import json
import tempfile
import os
import glob
from plugins.base_plugin import BasePlugin, PluginError

class Plugin(BasePlugin):
    name = "maigret"
    description = "Поиск по нику, ~2000 сайтов"
    category = "nickname"
    needs_browser = False
    requires_keys = []
    status = "stable"

    def run(self, query: str) -> list[dict]:
        with tempfile.TemporaryDirectory() as tmpdir:
            try:
                cmd = [
                    "maigret", query,
                    "-J", "ndjson",
                    "-fo", tmpdir,
                    "--no-color",
                    "--no-progressbar",
                    "--timeout", "15",
                    "--retries", "1",
                ]
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)

                # Ищем ЛЮБОЙ файл в папке (maigret может назвать его по-разному)
                all_files = glob.glob(os.path.join(tmpdir, "*"))
                report_file = None
                for f in all_files:
                    if os.path.isfile(f) and (f.endswith(".json") or f.endswith(".ndjson")):
                        report_file = f
                        break

                if not report_file:
                    return []

                findings = []
                with open(report_file, "r", encoding="utf-8") as f:
                    content = f.read().strip()
                    if not content:
                        return []

                    # Пробуем распарсить как ndjson (построчно)
                    for line in content.splitlines():
                        line = line.strip()
                        if not line:
                            continue
                        try:
                            item = json.loads(line)
                        except json.JSONDecodeError:
                            continue

                        status = item.get("status", {})
                        if status.get("status") == "Claimed":
                            url = item.get("url_user") or item.get("url")
                            site = item.get("sitename", "unknown")
                            if url:
                                findings.append({
                                    "type": "account",
                                    "source": self.name,
                                    "confidence": 0.9,
                                    "data": {"value": url, "site": site, "username": query},
                                    "via_browser": False,
                                    "cookies_enabled": False
                                })
                return findings

            except subprocess.TimeoutExpired:
                raise PluginError("Превышено время ожидания maigret")
            except Exception as e:
                raise PluginError(f"Ошибка запуска maigret: {e}")