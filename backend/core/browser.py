# backend/core/browser.py
import asyncio
from playwright.async_api import async_playwright
from core.settings import load_settings
from core.tor import check_tor_status

class BrowserManager:
    def __init__(self, use_tor=True, headless=True):
        self.use_tor = use_tor
        self.headless = headless
        self.settings = load_settings()["torbrowser"]

    async def start(self):
        self.playwright = await async_playwright().start()
        
        proxy = None
        if self.use_tor:
            status = check_tor_status()
            if status != "подключён":
                raise Exception("Tor не запущен! Включите демон или используйте --no-tor")
            proxy = {"server": "socks5://127.0.0.1:9050"}

        args = [
            "--disable-blink-features=AutomationControlled",
            "--no-sandbox",
            "--disable-dev-shm-usage"
        ]

        self.browser = await self.playwright.chromium.launch(
            headless=self.headless,
            proxy=proxy,
            args=args
        )
        
        context = await self.browser.new_context(
            locale=self.settings.get("language", "en-US"),
            timezone_id=self.settings.get("timezone", "UTC"),
        )
        self.page = await context.new_page()
        return self.page

    async def close(self):
        if hasattr(self, 'browser'):
            await self.browser.close()
        if hasattr(self, 'playwright'):
            await self.playwright.stop()