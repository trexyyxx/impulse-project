import os
import shutil
import subprocess
import sys

TOR_BROWSER_CANDIDATES = [
    os.path.expanduser("~/tor-browser/Browser/start-tor-browser"),
    os.path.expanduser("~/tor-browser/start-tor-browser.desktop"),
    "/opt/tor-browser/Browser/start-tor-browser",
    shutil.which("torbrowser-launcher"),
]

NORMAL_BROWSER_CANDIDATES = [
    shutil.which("firefox"),
    shutil.which("google-chrome"),
    shutil.which("chromium"),
    shutil.which("chromium-browser"),
    shutil.which("brave-browser"),
]


def _find(paths):
    for p in paths:
        if p and os.path.exists(p):
            return p
    return None


def run_browser_window(use_tor: bool = True, url: str = "https://check.torproject.org/"):
    if use_tor:
        tb = _find(TOR_BROWSER_CANDIDATES)
        if tb:
            print(f"[*] Запуск Tor Browser: {tb}")
            if tb.endswith(".desktop"):
                subprocess.Popen(["gtk-launch", os.path.basename(tb)])
            elif tb.endswith("start-tor-browser"):
                subprocess.Popen([tb, "--detach", url])
            else:
                subprocess.Popen([tb, url])
            return
        print("[!] Tor Browser не найден в ~/tor-browser.")
        print("    Ожидался: ~/tor-browser/Browser/start-tor-browser")
        print("    Открываю обычный браузер как запасной вариант...")

    # обычный браузер (или fallback, если Tor Browser не найден)
    nb = _find(NORMAL_BROWSER_CANDIDATES)
    if not nb:
        print("[!] Обычный браузер не найден (firefox/chromium/chrome).")
        print("    Установи: sudo apt install firefox")
        sys.exit(1)

    print(f"[*] Запуск обычного браузера: {nb}")
    subprocess.Popen([nb, url])