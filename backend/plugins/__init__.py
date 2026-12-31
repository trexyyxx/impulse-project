# backend/plugins/__init__.py
import importlib
from plugins.base_plugin import BasePlugin

PLUGIN_MODULES = [
    # Ники и аккаунты (4)
    "maigret", "sherlock", "whats_my_name", "social_analyzer"
    
    # Почта и утечки (7)
    "holehe", "h8mail", "haveibeenpwned", "leak_lookup", 
    "theharvester", "hunter", "intelx",
    
    # Телефоны (1)
    "phoneinfoga",
    
    # Домены, DNS, сертификаты (8)
    "sublist3r", "amass", "crtsh", "dnsdumpster", 
    "viewdns", "metagoofil", "wayback", "otx",
    
    # IP и инфраструктура (9)
    "shodan", "censys", "onyphe", "virustotal", "urlscan", 
    "greynoise", "abuseipdb", "ipinfo", "geoip",
    
    # Агрегаторы (2)
    "recon_ng", "spiderfoot",
    
    # Фото и метаданные (4)
    "exiftool", "flickr", "google_lens", "yandex_images",
    
    # Компании и реестры (3)
    "opencorporates", "crunchbase", "gleif",
    
    # Гео и карты (1)
    "overpass_turbo"
]

_CACHE = {}

def get_plugin(name: str):
    if name in _CACHE:
        return _CACHE[name]
    if name not in PLUGIN_MODULES:
        return None
    try:
        mod = importlib.import_module(f"plugins.{name}")
    except Exception:
        return None
    
    for attr in dir(mod):
        obj = getattr(mod, attr)
        if isinstance(obj, type) and issubclass(obj, BasePlugin) and obj is not BasePlugin:
            _CACHE[name] = obj
            return obj
    return None

def all_plugins():
    return list(PLUGIN_MODULES)
