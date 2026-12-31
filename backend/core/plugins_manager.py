# backend/core/plugins_manager.py
from plugins import all_plugins, get_plugin
from core.case import Case

def list_plugins() -> list[str]:
    """Возвращает список всех плагинов из реестра."""
    return all_plugins()

def get_plugin_status(name: str) -> str:
    """Проверяет статус плагина: есть ли файл, класс, и не пустой ли он."""
    cls = get_plugin(name)
    if not cls:
        return f"[-] Плагин '{name}' не найден или пустой."
    
    # Проверяем, реализован ли метод run
    # Если run возвращает пустой список, но не падает - считаем его заглушкой
    try:
        # Создаем фейковый кейс для проверки
        c = Case("_test_", create=True)
        plugin_instance = cls(c)
        
        # Проверяем, является ли он заглушкой (по описанию или коду)
        # (Костыльный метод: если в исходнике есть "TODO", значит заглушка)
        import inspect
        source = inspect.getsource(cls.run)
        if "TODO" in source or "return []" in source and "self.case.log" not in source:
            return f"[!] Плагин '{name}' существует, но пока не реализован (заглушка)."
        
        return f"[+] Плагин '{name}' готов к работе."
    except Exception as e:
        return f"[-] Ошибка проверки '{name}': {e}"