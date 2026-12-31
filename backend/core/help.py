# backend/core/help.py

# ANSI цвета
CYAN = "\033[96m"
YELLOW = "\033[93m"
GREEN = "\033[92m"
RED = "\033[91m"
MAGENTA = "\033[95m"
DIM = "\033[2m"
BOLD = "\033[1m"
RESET = "\033[0m"


def print_full_help():
    print(f"""
{CYAN}╔══════════════════════════════════════════════════════════════╗
║                     IMPULSE — ПОЛНАЯ СПРАВКА                 ║
╚══════════════════════════════════════════════════════════════╝{RESET}

{YELLOW}[ БАЗОВЫЕ КОМАНДЫ ]{RESET}
  {BOLD}impulse new{RESET} <имя>                       - создать новый кейс
  {BOLD}impulse list{RESET}                            - список всех кейсов
  {BOLD}impulse delete{RESET} <имя>                    - удалить кейс целиком
  {BOLD}impulse clear{RESET} [--case <имя>]            - очистить находки и журнал кейса
  {BOLD}impulse correlate{RESET} [--case <имя>]        - построить связи (по умолчанию: default)
  {BOLD}impulse export{RESET} [--case <имя>]           - экспортировать кейс (--format json|html)
  {BOLD}impulse journal{RESET} [--case <имя>]          - журнал действий
  {BOLD}impulse plugins{RESET} --list                  - список всех 39 плагинов
  {BOLD}impulse plugins{RESET} --categories            - список категорий плагинов
  {BOLD}impulse plugins{RESET} --status <плагин>       - статус конкретного плагина
  {BOLD}impulse model{RESET} --status                  - проверить наличие модели ИИ
  {BOLD}impulse model{RESET} --download                - скачать модель Qwen 1.5B (~1 ГБ)
  {BOLD}impulse model{RESET} --remove                  - удалить модель
  {BOLD}impulse keys{RESET} --list                     - список API-ключей
  {BOLD}impulse keys{RESET} --add <сервис> <ключ>      - добавить API-ключ
  {BOLD}impulse keys{RESET} --remove <сервис>          - удалить API-ключ
  {BOLD}impulse ask{RESET} "вопрос" [--case <имя>]     - спросить локального ИИ
  {BOLD}impulse --browser{RESET}                       - открыть Tor Browser
  {BOLD}impulse --browser --no-tor{RESET}              - открыть обычный браузер (без Tor)
  {BOLD}impulse --browser-no-tor{RESET}                - то же самое, короткий алиас
  {BOLD}impulse --settings{RESET}                      - показать настройки
  {BOLD}impulse --help{RESET}                          - эта справка

{YELLOW}[ ПОИСК ПО ТИПАМ ДАННЫХ ]{RESET}
  {BOLD}impulse nick{RESET} <ник> [--case <имя>]        - поиск по нику (4 плагина)
  {BOLD}impulse email{RESET} <почта> [--case <имя>]     - поиск по почте (7 плагинов)
  {BOLD}impulse phone{RESET} <номер> [--case <имя>]     - поиск по телефону (1 плагин)
  {BOLD}impulse domain{RESET} <домен> [--case <имя>]    - поиск по домену (8 плагинов)
  {BOLD}impulse ip{RESET} <ip> [--case <имя>]           - поиск по IP (9 плагинов)
  {BOLD}impulse company{RESET} <название> [--case <имя>] - поиск по компаниям (3 плагина)
  {BOLD}impulse image{RESET} <путь/url> [--case <имя>]  - поиск по фото (4 плагина)
  {BOLD}impulse geo{RESET} <координаты> [--case <имя>]  - геолокация (1 плагин)
  {BOLD}impulse all{RESET} <запрос> [--case <имя>]      - запустить ВСЕ 39 плагинов

{YELLOW}[ ФЛАГИ ]{RESET}
  --case <имя>              - имя кейса (по умолчанию "default")
  --plugin <имя>            - запустить конкретный плагин
  --parallel <N>            - потоков (по умолчанию: 3)
  --timeout <сек>           - таймаут (по умолчанию: 30)
  --allow-experimental      - включить нестабильные плагины

{YELLOW}[ ПРИМЕРЫ ]{RESET}
  impulse new testlol
  impulse nick durov --case testlol --timeout 300
  impulse phone +79991234567 --case testlol
  impulse ask "Кто это такой?" --case testlol
  impulse export --case testlol --format html --out report.html
  impulse model --status --json
  impulse --browser
  impulse --browser --no-tor

{DIM}Документация: https://impulse.vercel.app{RESET}
{DIM}GitHub:        https://github.com/impulse-project{RESET}
""")


# Алиас на случай, если где-то вызывается старое имя
print_help = print_full_help