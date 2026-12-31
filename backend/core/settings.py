# backend/core/settings.py
import json
import subprocess
from core.config import CONFIG_FILE

DEFAULT_SETTINGS = {
    "torbrowser": {
        "bridge": "none",
        "cookies": "memory",
        "history": "none",
        "language": "en-US",
        "timezone": "UTC",
        "user_agent": "random",
        "screenshots": True,
        "headless": False,
    }
}

def load_settings() -> dict:
    if not CONFIG_FILE.exists():
        return DEFAULT_SETTINGS.copy()
    try:
        return json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
    except Exception:
        return DEFAULT_SETTINGS.copy()

def save_settings(settings: dict):
    CONFIG_FILE.write_text(json.dumps(settings, ensure_ascii=False, indent=2), encoding="utf-8")

def is_vpn_active() -> bool:
    try:
        result = subprocess.run(["ip", "link", "show"], capture_output=True, text=True)
        return any(iface in result.stdout for iface in ["tun0", "wg0", "ppp0", "tap0"])
    except Exception:
        return False

def cmd_settings(args):
    settings = load_settings()
    if args.settings_torbrowser is not None:
        if not args.settings_torbrowser:
            print("[*] Настройки Tor Browser:")
            for k, v in settings["torbrowser"].items():
                print(f"  {k}: {v}")
            return
        for param in args.settings_torbrowser:
            if "=" in param:
                k, v = param.split("=", 1)
                if v.lower() == "true": v = True
                elif v.lower() == "false": v = False
                settings["torbrowser"][k] = v
        save_settings(settings)
        print("[+] Настройки Tor Browser обновлены.")
        return

    if args.settings_privacy:
        settings["privacy_mode"] = args.settings_privacy
        save_settings(settings)
        print(f"[+] Режим приватности: {args.settings_privacy}")
        return

    # Если просто --settings
    print("[*] Текущие настройки:")
    print(json.dumps(settings, indent=2, ensure_ascii=False))