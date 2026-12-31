# backend/core/correlator.py
class Correlator:
    def __init__(self, case):
        self.case = case

    def run(self):
        findings = self.case.get_findings()
        if not findings:
            return

        # Простая логика: ищем одинаковые значения (value) у разных типов
        values_map = {}
        for f in findings:
            val = str(f.get("data", {}).get("value", "")).lower().strip()
            if val:
                if val not in values_map:
                    values_map[val] = []
                values_map[val].append(f)

        # Выводим в журнал найденные связи
        for val, items in values_map.items():
            if len(items) > 1:
                sources = [i["source"] for i in items]
                self.case.log("correlator", "link_found", {
                    "value": val, 
                    "sources": sources,
                    "count": len(items)
                })