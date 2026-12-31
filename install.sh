#!/usr/bin/env bash
# install.sh
set -e

echo "[*] Установка Impulse..."

# 1. Проверка, что мы в корне проекта
if [ ! -f "backend/main.py" ]; then
    echo "[-] Ошибка: запусти install.sh из корня impulse-project/"
    exit 1
fi

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_MAIN="$PROJECT_DIR/backend/main.py"

# 2. Проверка Python и Node
if ! command -v python3 &> /dev/null; then
    echo "[-] Python3 не найден. Установи: sudo apt install python3"
    exit 1
fi

if ! command -v node &> /dev/null; then
    echo "[!] Внимание: Node.js не найден. GUI работать не будет (только CLI)."
fi

# 3. Установка зависимостей (если есть venv)
if [ -d "$PROJECT_DIR/.venv" ]; then
    echo "[*] Установка Python-зависимостей в venv..."
    source "$PROJECT_DIR/.venv/bin/activate"
    pip install -r "$PROJECT_DIR/backend/requirements.txt"
else
    echo "[!] venv не найден. Рекомендуется создать: python3 -m venv .venv"
fi

# 4. Установка sherlock (системно)
if ! command -v sherlock &> /dev/null; then
    echo "[*] Установка sherlock..."
    pip install sherlock-project
fi

# 5. Симлинк
chmod +x "$BACKEND_MAIN"
sudo ln -sf "$BACKEND_MAIN" /usr/local/bin/impulse

echo "[+] Готово! Проверь: impulse --help"