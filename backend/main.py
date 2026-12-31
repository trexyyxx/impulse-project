#!/usr/bin/env python3
# backend/main.py
import argparse
import sys
import os
import shutil

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.case import Case, CaseError
from core.runner import Runner
from core.settings import cmd_settings, is_vpn_active

PLUGIN_GROUPS = {
    "nick": ["maigret", "sherlock", "whats_my_name", "social_analyzer"],
    "email": ["holehe", "h8mail", "haveibeenpwned", "leak_lookup", "theharvester", "hunter", "intelx"],
    "phone": ["phoneinfoga"],
    "domain": ["sublist3r", "amass", "crtsh", "dnsdumpster", "viewdns", "metagoofil", "wayback", "otx"],
    "ip": ["shodan", "censys", "onyphe", "virustotal", "urlscan", "greynoise", "abuseipdb", "ipinfo", "geoip"],
    "company": ["opencorporates", "crunchbase", "gleif"],
    "image": ["exiftool", "flickr", "google_lens", "yandex_images"],
    "geo": ["overpass_turbo"],
}

# Агрегаторы, которые не входят в группы, но должны запускаться в "all"
EXTRA_PLUGINS = ["recon_ng", "spiderfoot"]


def get_case(name):
    case_name = name or "default"
    try:
        return Case(case_name)
    except CaseError:
        if case_name == "default":
            print("[*] Кейс 'default' не найден, создаю автоматически...")
            return Case(case_name, create=True)
        print(f"[-] Кейс '{case_name}' не найден.")
        sys.exit(1)


def cmd_new(args):
    try:
        c = Case(args.name, create=True)
        print(f"[+] Кейс создан: {c.path}")
    except CaseError as e:
        print(f"[-] Ошибка: {e}")
        sys.exit(1)


def cmd_list(args):
    cases = Case.list_cases()
    if not cases:
        print("[*] Нет созданных кейсов.")
    else:
        print("[+] Список кейсов:")
        for name in cases:
            print(f"  - {name}")


def cmd_delete(args):
    c = get_case(args.name)
    shutil.rmtree(c.path)
    print(f"[+] Кейс '{args.name}' удален.")


def cmd_clear(args):
    c = get_case(args.case)
    if c.findings_jsonl.exists():
        c.findings_jsonl.write_text("", encoding="utf-8")
    if c.journal_path.exists():
        c.journal_path.write_text("", encoding="utf-8")
    if getattr(c, "findings_json", None) and c.findings_json.exists():
        c.findings_json.unlink()
    print(f"[+] Данные кейса '{c.name}' очищены (findings + journal).")


def cmd_run_group(args, group_name):
    c = get_case(args.case)
    plugins = args.plugin if args.plugin else PLUGIN_GROUPS.get(group_name, [])
    if not plugins:
        print(f"[-] Для группы '{group_name}' не задано плагинов.")
        sys.exit(1)
    print(f"[*] Запрос: {args.query} | Группа: {group_name} | Плагинов: {len(plugins)}")
    runner = Runner(c, parallel=args.parallel, timeout=args.timeout)
    results = runner.run_many(plugins, args.query, allow_experimental=args.allow_experimental)
    print("\n[+] Результаты:")
    for r in results:
        status = "OK" if r.get("ok") else "FAIL"
        print(f"  {r['plugin']:<15} | {status:<4} | найдено: {r.get('count', 0)}")


def cmd_run_all(args):
    c = get_case(args.case)

    all_plugins = []
    for group in PLUGIN_GROUPS.values():
        all_plugins.extend(group)
    all_plugins.extend(EXTRA_PLUGINS)

    # убираем дубликаты, сохраняя порядок
    seen = set()
    all_plugins = [p for p in all_plugins if not (p in seen or seen.add(p))]

    print(f"[*] Запрос: {args.query} | ВСЕ плагины ({len(all_plugins)})")
    runner = Runner(c, parallel=args.parallel, timeout=args.timeout)
    results = runner.run_many(all_plugins, args.query, allow_experimental=args.allow_experimental)
    print("\n[+] Результаты:")
    for r in results:
        status = "OK" if r.get("ok") else "FAIL"
        print(f"  {r['plugin']:<15} | {status:<4} | найдено: {r.get('count', 0)}")


def cmd_correlate(args):
    c = get_case(args.case)
    from core.correlator import Correlator
    Correlator(c).run()
    print(f"[+] Корреляция для кейса '{c.name}' выполнена.")


def cmd_export(args):
    c = get_case(args.case)
    from core.export import export_case
    export_case(c, args.format, args.out)
    print(f"[+] Экспортировано в {args.out} ({args.format})")


def cmd_journal(args):
    c = get_case(args.case)
    from core.journal import read_journal, clear_journal
    if args.clear:
        clear_journal(c)
        print("[+] Журнал очищен.")
        return
    entries = read_journal(c, tail=args.tail)
    for e in entries:
        print(e)


def cmd_plugins(args):
    from core.plugins_manager import list_plugins, get_plugin_status
    if args.list:
        print("[+] Доступные плагины:")
        for p in list_plugins():
            print(f"  - {p}")
    elif args.status:
        print(get_plugin_status(args.status))
    elif args.categories:
        print("[+] Категории:")
        for cat, plist in PLUGIN_GROUPS.items():
            print(f"  {cat}: {len(plist)} плагинов")


def cmd_model(args):
    from core.model_manager import download_model, remove_model, model_status
    if args.download:
        download_model()
    elif args.remove:
        remove_model()
    else:
        if getattr(args, "json", False):
            import json
            print(json.dumps(model_status(), ensure_ascii=False), flush=True)
        else:
            model_status()


def cmd_keys(args):
    c = get_case(None)
    from core.keys import load_keys, save_keys
    keys = load_keys(c)
    if args.add:
        service, key = args.add
        keys[service] = key
        save_keys(c, keys)
        print(f"[+] Ключ для {service} сохранен.")
    elif args.remove:
        if args.remove in keys:
            del keys[args.remove]
            save_keys(c, keys)
            print(f"[+] Ключ для {args.remove} удален.")
        else:
            print("[-] Ключ не найден.")
    else:
        print("[+] Сохраненные ключи:")
        for k, v in keys.items():
            print(f"  - {k}: {v[:5]}...{v[-5:] if len(v) > 10 else ''}")


def cmd_ask(args):
    c = get_case(args.case)
    question = args.question.lower()
    if "телефон" in question or "номер" in question:
        findings = c.get_findings()
        phones = [f for f in findings if f.get("type") == "phone"]
        if not phones:
            print("[-] В кейсе нет информации о телефонах.")
            return
        print("\n[+] Информация о телефонах в кейсе:")
        for p in phones:
            val = p.get("data", {}).get("value", "Неизвестно")
            info = p.get("data", {}).get("info", "")
            print(f"  - {val} | {info}")
        return

    from ai.engine import AIEngine
    print(f"[*] ИИ обрабатывает вопрос: '{args.question}'...")
    try:
        engine = AIEngine()
        for chunk in engine.generate_response(c, args.question, stream=True):
            print(chunk, end="", flush=True)
        print("\n")
    except Exception as e:
        print(f"\n[-] Ошибка ИИ: {e}")


def build_parser():
    parser = argparse.ArgumentParser(prog="impulse", add_help=False)
    sub = parser.add_subparsers(dest="command")

    p = sub.add_parser("new")
    p.add_argument("name")
    p.set_defaults(func=cmd_new)

    p = sub.add_parser("list")
    p.set_defaults(func=cmd_list)

    p = sub.add_parser("delete")
    p.add_argument("name")
    p.set_defaults(func=cmd_delete)

    p = sub.add_parser("clear")
    p.add_argument("--case", default=None)
    p.set_defaults(func=cmd_clear)

    p = sub.add_parser("correlate")
    p.add_argument("--case", default=None)
    p.set_defaults(func=cmd_correlate)

    p = sub.add_parser("export")
    p.add_argument("--case", default=None)
    p.add_argument("--format", choices=["json", "html"], default="json")
    p.add_argument("--out", default="report.json")
    p.set_defaults(func=cmd_export)

    p = sub.add_parser("journal")
    p.add_argument("--case", default=None)
    p.add_argument("--tail", type=int, default=50)
    p.add_argument("--clear", action="store_true")
    p.set_defaults(func=cmd_journal)

    p = sub.add_parser("plugins")
    p.add_argument("--list", action="store_true")
    p.add_argument("--status", type=str, default=None)
    p.add_argument("--categories", action="store_true")
    p.set_defaults(func=cmd_plugins)

    p = sub.add_parser("model")
    p.add_argument("--status", action="store_true")
    p.add_argument("--download", action="store_true")
    p.add_argument("--remove", action="store_true")
    p.add_argument("--json", action="store_true", help="Машиночитаемый вывод статуса")
    p.set_defaults(func=cmd_model)

    p = sub.add_parser("keys")
    p.add_argument("--list", action="store_true")
    p.add_argument("--add", nargs=2, metavar=("SERVICE", "KEY"))
    p.add_argument("--remove", type=str)
    p.set_defaults(func=cmd_keys)

    p = sub.add_parser("ask")
    p.add_argument("question", help="Вопрос к локальному ИИ")
    p.add_argument("--case", default=None)
    p.set_defaults(func=cmd_ask)

    for grp in PLUGIN_GROUPS:
        p = sub.add_parser(grp)
        p.add_argument("query")
        p.add_argument("--case", default=None)
        p.add_argument("--plugin", nargs="+", default=[])
        p.add_argument("--parallel", type=int, default=3)
        p.add_argument("--timeout", type=int, default=30)
        p.add_argument("--allow-experimental", action="store_true")
        p.set_defaults(func=lambda a, g=grp: cmd_run_group(a, g))

    p = sub.add_parser("all")
    p.add_argument("query")
    p.add_argument("--case", default=None)
    p.add_argument("--parallel", type=int, default=3)
    p.add_argument("--timeout", type=int, default=30)
    p.add_argument("--allow-experimental", action="store_true")
    p.set_defaults(func=cmd_run_all)

    return parser


def handle_browser_flags():
    if "--browser" not in sys.argv and "--browser-no-tor" not in sys.argv:
        return False

    no_tor = "--no-tor" in sys.argv or "--browser-no-tor" in sys.argv

    from core.browser_window import run_browser_window

    if no_tor:
        if is_vpn_active():
            print("\033[93m[!] Режим без Tor, но VPN активен.\033[0m")
        else:
            print("\033[91m[!] ВНИМАНИЕ: Браузер без Tor и без VPN.\033[0m")
            try:
                input("\nНажми Enter, чтобы продолжить...")
            except EOFError:
                pass
        run_browser_window(use_tor=False)
    else:
        run_browser_window(use_tor=True)
    return True


def main():
    if "--help" in sys.argv or "-h" in sys.argv or len(sys.argv) == 1:
        from core.banner import print_banner
        from core.help import print_full_help
        print_banner("не проверен")
        print_full_help()
        return

    if "--version" in sys.argv:
        from core.banner import VERSION
        print(f"Impulse {VERSION}")
        return

    if handle_browser_flags():
        return

    if any(a.startswith("--settings") for a in sys.argv):
        sp = argparse.ArgumentParser(prog="impulse --settings")
        sp.add_argument("--settings", action="store_true")
        sp.add_argument("--settings-torbrowser", nargs="*", default=None)
        sp.add_argument("--settings-privacy", choices=["strict", "normal"], default=None)
        args = sp.parse_args()
        cmd_settings(args)
        return

    parser = build_parser()
    args = parser.parse_args()
    if hasattr(args, "func"):
        args.func(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()