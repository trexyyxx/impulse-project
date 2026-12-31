# backend/plugins/whats_my_name.py
import subprocess
import re
from plugins.base_plugin import BasePlugin, PluginError

class Plugin(BasePlugin):
    name = "whats_my_name"
    description = "Curated-поиск по нику (WebBreacher)"
    category = "nickname"
    needs_browser = False
    requires_keys = []
    status = "stable"

    BAD_SITES = {
        "telegram", "whatsapp", "paypal", "tiktok", "discords",
        "1337x", "animeworld", "rarible", "f3", "cults3d", "fandom",
        "dailykos", "hubski", "opennet", "kvinneguiden", "diskusjon",
        "furaffinity", "hunting", "velomania", "championat", "mercadolivre",
        "smule", "slideshare", "authorstream", "fixya", "interpals",
        "social.tchncs.de", "realmeye", "shelf", "scribd", "discord"
    }

    def run(self, query: str) -> list[dict]:
        try:
            cmd = ["sherlock", query, "--print-found", "--timeout", "10", "--no-color"]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=self.timeout)
            output = result.stdout
        except subprocess.TimeoutExpired:
            raise PluginError("Превышено время ожидания sherlock")
        except Exception as e:
            raise PluginError(f"Ошибка запуска: {e}")

        findings = []
        for line in output.splitlines():
            match = re.search(r"\[\+\]\s+([^:]+):\s+(https?://\S+)", line)
            if not match:
                continue
            site, url = match.group(1).strip().lower(), match.group(2).strip()
            if any(bad in site for bad in self.BAD_SITES):
                continue
            findings.append({
                "type": "account",
                "source": self.name,
                "confidence": 0.8,
                "data": {"value": url, "site": site, "username": query}
            })
        return findings