# backend/plugins/social_analyzer.py
from importlib import import_module
from plugins.base_plugin import BasePlugin, PluginError

class Plugin(BasePlugin):
    name = "social_analyzer"
    description = "Профили по нику с оценкой совпадения"
    category = "nickname"
    needs_browser = False
    requires_keys = []
    status = "stable"

    def run(self, query: str) -> list[dict]:
        try:
            SocialAnalyzer = import_module("social-analyzer").SocialAnalyzer()
            results = SocialAnalyzer.run_as_object(
                username=query,
                silent=True,
                output="json",
                filter="good",
                profiles="detected",
            )
        except ImportError:
            raise PluginError("social-analyzer не установлен. Выполни: pip install social-analyzer")
        except Exception as e:
            raise PluginError(f"Ошибка social-analyzer: {e}")

        if not results or "detected" not in results:
            return []

        findings = []
        for item in results.get("detected", []):
            if isinstance(item, dict) and item.get("link"):
                findings.append({
                    "type": "account",
                    "source": self.name,
                    "confidence": 0.8,
                    "data": {
                        "value": item["link"],
                        "site": item.get("title", "unknown"),
                        "username": query
                    }
                })
        return findings
        