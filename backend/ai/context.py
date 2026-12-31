# backend/ai/context.py
from core.case import Case

# Список важных сервисов (по ним даём больше анализа)
IMPORTANT_SITES = [
    "vk.com", "github.com", "gitlab.com", "telegram", "t.me", "reddit.com",
    "twitter.com", "x.com", "youtube.com", "twitch.tv", "steamcommunity",
    "instagram.com", "facebook.com", "tryhackme.com", "habr.com",
    "pikabu.ru", "spotify.com", "yandex.ru", "music.yandex",
    "linkedin.com", "discord", "tiktok.com", "dribbble.com", "behance.net"
]

def get_case_summary(case: Case, question: str = "") -> dict:
    findings = case.get_findings()

    types_count = {}
    for f in findings:
        t = f.get("type", "unknown")
        types_count[t] = types_count.get(t, 0) + 1

    # Разделяем на важные и прочие
    important_accounts = []
    other_accounts = []
    phones = []
    emails = []
    other = []

    for f in findings:
        typ = f.get("type", "unknown")
        data = f.get("data", {})
        val = str(data.get("value", ""))
        src = f.get("source", "unknown")

        if typ == "account":
            if any(site in val.lower() for site in IMPORTANT_SITES):
                important_accounts.append((val, src))
            else:
                other_accounts.append((val, src))
        elif typ == "phone":
            phones.append((val, data.get("info", ""), src))
        elif typ == "email_registration":
            emails.append((val, data.get("info", ""), src))
        else:
            other.append((val, data.get("info", ""), src))

    sections = []

    # 1. Телефоны
    if phones:
        sections.append("--- ТЕЛЕФОНЫ ---")
        for val, info, src in phones:
            sections.append(f"{val} | {info} (источник: {src})")

    # 2. Важные аккаунты
    if important_accounts:
        sections.append("--- ВАЖНЫЕ АККАУНТЫ (ВК, Гитхаб, ТГ, Реддит и т.д.) ---")
        for val, src in important_accounts:
            sections.append(f"{val} (источник: {src})")

    # 3. Почты
    if emails:
        sections.append("--- EMAIL/РЕГИСТРАЦИИ ---")
        for val, info, src in emails:
            sections.append(f"{val} | {info}")

    # 4. Прочие аккаунты (обобщённо, без спама)
    if other_accounts:
        sites = set()
        for val, src in other_accounts:
            # вытаскиваем домен для обобщения
            try:
                domain = val.split("//")[1].split("/")[0]
                sites.add(domain)
            except Exception:
                pass
        sections.append(f"--- ПРОЧИЕ АККАУНТЫ ({len(other_accounts)} шт.) ---")
        sections.append("Сайты: " + ", ".join(sorted(sites)[:20]))

    # 5. Прочее (документы, поддомены и т.д.)
    if other:
        sections.append(f"--- ПРОЧИЕ ДАННЫЕ ({len(other)} шт.) ---")
        for val, info, src in other[:10]:
            sections.append(f"{val} | {info}")

    return {
        "total_findings": len(findings),
        "types_count": types_count,
        "recent_findings": sections,
        "correlations": "см. журнал"
    }