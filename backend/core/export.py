# backend/core/export.py
import json
import html

def export_case(case, fmt="json", out="report.json"):
    findings = case.get_findings()
    
    if fmt == "json":
        with open(out, "w", encoding="utf-8") as f:
            json.dump({"case": case.name, "findings": findings}, f, ensure_ascii=False, indent=2)
            
    elif fmt == "html":
        # Разделяем находки по типам для удобства
        phones = [f for f in findings if f.get("type") == "phone"]
        accounts = [f for f in findings if f.get("type") == "account"]
        docs = [f for f in findings if f.get("type") == "document"]
        others = [f for f in findings if f.get("type") not in ("phone", "account", "document")]

        html_content = f"""<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <title>Impulse Report: {case.name}</title>
    <style>
        body {{ background-color: #1e1e2e; color: #cdd6f4; font-family: 'Consolas', monospace; padding: 20px; }}
        h1 {{ color: #00ffaa; border-bottom: 2px solid #00ffaa; padding-bottom: 10px; }}
        h2 {{ color: #89b4fa; margin-top: 30px; }}
        .card {{ background-color: #181825; border: 1px solid #313244; border-radius: 8px; padding: 15px; margin-bottom: 15px; }}
        .phone {{ border-left: 4px solid #f38ba8; }}
        .account {{ border-left: 4px solid #a6e3a1; }}
        .doc {{ border-left: 4px solid #fab387; }}
        a {{ color: #89b4fa; text-decoration: none; }}
        a:hover {{ text-decoration: underline; }}
        .source {{ color: #6c7086; font-size: 0.9em; margin-bottom: 5px; }}
        .value {{ font-size: 1.1em; word-break: break-all; }}
        .info {{ color: #bac2de; margin-top: 5px; font-size: 0.95em; }}
    </style>
</head>
<body>
    <h1>Отчет по кейсу: {case.name}</h1>
    <p>Всего найдено узлов: <b>{len(findings)}</b></p>
"""
        # 1. Телефоны
        if phones:
            html_content += "<h2>📱 Телефоны</h2>"
            for p in phones:
                val = html.escape(str(p.get("data", {}).get("value", "")))
                info = html.escape(str(p.get("data", {}).get("info", "")))
                src = html.escape(str(p.get("source", "")))
                html_content += f"""
                <div class="card phone">
                    <div class="source">Источник: {src}</div>
                    <div class="value"><b>{val}</b></div>
                    <div class="info">{info}</div>
                </div>"""

        # 2. Аккаунты (ники)
        if accounts:
            html_content += "<h2>👤 Аккаунты</h2>"
            for a in accounts:
                val = html.escape(str(a.get("data", {}).get("value", "")))
                site = html.escape(str(a.get("data", {}).get("site", "")))
                src = html.escape(str(a.get("source", "")))
                html_content += f"""
                <div class="card account">
                    <div class="source">Источник: {src} | Сайт: {site}</div>
                    <div class="value"><a href="{val}" target="_blank">{val}</a></div>
                </div>"""

        # 3. Ссылки и дорки (документы)
        if docs:
            html_content += f"<h2>🔗 Дорки и ссылки ({len(docs)})</h2>"
            for d in docs:
                val = html.escape(str(d.get("data", {}).get("value", "")))
                info = html.escape(str(d.get("data", {}).get("info", "")))
                src = html.escape(str(d.get("source", "")))
                # Делаем ссылку кликабельной, но укорачиваем текст для красоты
                short_url = val[:100] + "..." if len(val) > 100 else val
                html_content += f"""
                <div class="card doc">
                    <div class="source">Источник: {src} | {info}</div>
                    <div class="value"><a href="{val}" target="_blank">{short_url}</a></div>
                </div>"""

        # 4. Всё остальное
        if others:
            html_content += "<h2>📄 Другие данные</h2>"
            for o in others:
                val = html.escape(str(o.get("data", {}).get("value", "")))
                src = html.escape(str(o.get("source", "")))
                typ = html.escape(str(o.get("type", "")))
                html_content += f"""
                <div class="card">
                    <div class="source">Источник: {src} | Тип: {typ}</div>
                    <div class="value">{val}</div>
                </div>"""

        html_content += """
</body>
</html>"""

        with open(out, "w", encoding="utf-8") as f:
            f.write(html_content)