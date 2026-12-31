# backend/plugins/phoneinfoga.py
import subprocess
import re
from plugins.base_plugin import BasePlugin, PluginError

class Plugin(BasePlugin):
    name = "phoneinfoga"
    description = "Анализ номера и генерация дорков"
    category = "phone"
    needs_browser = False
    requires_keys = []
    status = "stable"

    def run(self, query: str) -> list[dict]:
        findings = []

        try:
            cmd = ["phoneinfoga", "scan", "-n", query]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=self.timeout)
            
            # Очищаем от цветовых кодов
            clean_output = re.sub(r'\x1b\[[0-9;]*m', '', result.stdout)

            # 1. Базовая инфа (Страна, формат)
            country_match = re.search(r"Country:\s*([A-Z]{2})", clean_output)
            country = country_match.group(1) if country_match else "Неизвестно"

            local_match = re.search(r"Local:\s*(.+)", clean_output)
            local_fmt = local_match.group(1).strip() if local_match else ""

            findings.append({
                "type": "phone",
                "source": self.name,
                "confidence": 0.95,
                "data": {
                    "value": f"Номер {query}",
                    "info": f"Страна: {country} | Локальный формат: {local_fmt}"
                }
            })

            # 2. Извлекаем дорки (Google-ссылки) из вывода
            # Ищем все строки, которые начинаются с URL: https://www.google.com/search...
            dork_urls = re.findall(r"URL:\s+(https://www\.google\.com/search\S+)", clean_output)
            
            for dork in dork_urls:
                findings.append({
                    "type": "document", # Используем тип document, чтобы это не ломало фильтры телефонов
                    "source": self.name,
                    "confidence": 0.9,
                    "data": {
                        "value": dork,
                        "info": "Google Dork для поиска номера"
                    }
                })

        except Exception as e:
            raise PluginError(f"Ошибка phoneinfoga: {e}")

        return findings