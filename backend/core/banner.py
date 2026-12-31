# backend/core/banner.py
import os

VERSION = "0.1.0-alpha"

LOGO = r"""
██╗███╗   ███╗██████╗ ██╗   ██╗██╗     ███████╗███████╗
██║████╗ ████║██╔══██╗██║   ██║██║     ██╔════╝██╔════╝
██║██╔████╔██║██████╔╝██║   ██║██║     ███████╗█████╗  
██║██║╚██╔╝██║██╔═══╝ ██║   ██║██║     ╚════██║██╔══╝  
██║██║ ╚═╝ ██║██║     ╚██████╔╝███████╗███████║███████╗
╚═╝╚═╝     ╚═╝╚═╝      ╚═════╝ ╚══════╝╚══════╝╚══════╝
"""

def print_banner(tor_status: str = "не проверен"):
    os.system("clear" if os.name == "posix" else "cls")
    print("\033[96m" + LOGO + "\033[0m")
    print("  \033[90mLocal OSINT Framework\033[0m")
    print(f"  \033[90mВерсия: {VERSION}\033[0m")
    print(f"  \033[90mTor:    {tor_status}\033[0m")