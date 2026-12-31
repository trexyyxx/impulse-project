# backend/core/tor.py
import socket
import subprocess
import time
import os

def check_tor_status() -> str:
    """Проверяет, запущен ли Tor на порту 9050."""
    try:
        with socket.create_connection(("127.0.0.1", 9050), timeout=2):
            return "подключён"
    except (socket.timeout, ConnectionRefusedError):
        return "не подключён (демон не запущен)"
    except Exception as e:
        return f"ошибка проверки: {e}"

def start_tor() -> bool:
    """Пытается запустить системный демон Tor."""
    try:
        # Проверяем, установлен ли tor
        if subprocess.run(["which", "tor"], capture_output=True).returncode != 0:
            print("[-] Tor не установлен в системе. Выполни: sudo apt install tor")
            return False
            
        print("[*] Попытка запустить Tor в фоне...")
        # Запускаем tor в фоне
        subprocess.Popen(["tor"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        
        # Даем ему 5 секунд на инициализацию
        for _ in range(5):
            time.sleep(1)
            if check_tor_status() == "подключён":
                return True
        return False
    except Exception as e:
        print(f"[-] Ошибка запуска Tor: {e}")
        return False

def setup_tor_bridge(bridge_type: str):
    """
    Заглушка для настройки мостов (Snowflake/obfs4).
    В реальности здесь нужно менять /etc/tor/torrc и перезапускать демон.
    """
    if bridge_type == "none":
        return "Мосты отключены"
    elif bridge_type == "snowflake":
        return "Мост Snowflake выбран (требуется настройка torrc)"
    elif bridge_type == "obfs4":
        return "Мост obfs4 выбран (требуется настройка torrc)"
    else:
        return f"Неизвестный тип моста: {bridge_type}"