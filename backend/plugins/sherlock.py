# backend/plugins/sherlock.py
import subprocess
import re
from plugins.base_plugin import BasePlugin, PluginError

class Plugin(BasePlugin):
    name = "sherlock"
    description = "Быстрая проверка ника по 400+ сайтам"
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
            # Запускаем sherlock с флагами для быстрого вывода
            cmd = ["sherlock", query, "--print-found", "--timeout", "10", "--no-color"]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=self.timeout)
            
            if result.returncode != 0:
                if "command not found" in result.stderr.lower():
                    raise PluginError("sherlock не установлен. Выполни: pip install sherlock-project")

            output = result.stdout
        except subprocess.TimeoutExpired:
            raise PluginError("Превышено время ожидания sherlock")
        except Exception as e:
            raise PluginError(f"Ошибка запуска sherlock: {e}")

        findings = []
        
        # Парсим вывод. Строки выглядят так: [+] Site: URL
        # Используем регулярку, которая ищет [+] , потом название сайта до :, потом URL.
        for line in output.splitlines():
            match = re.search(r"\[\+\]\s+(.+?):\s+(https?://\S+)", line)
            if match:
                site_name = match.group(1).strip().lower()
                url = match.group(2).strip()
                
                # Отсеиваем известный мусор
                if any(bad in site_name for bad in self.BAD_SITES):
                    continue
                    
                findings.append({
                    "type": "account",
                    "source": self.name,
                    "confidence": 0.75,
                    "data": {
                        "value": url,
                        "site": site_name,
                        "username": query
                    }
                })
        
        return findings