# backend/core/model_manager.py
import os
import sys
import urllib.request
from pathlib import Path
from core.config import MODELS_DIR

# Прямая ссылка на GGUF-файл (Qwen2.5-1.5B-Instruct-Q4_K_M)
MODEL_URL_1_5B = "https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/resolve/main/qwen2.5-1.5b-instruct-q4_k_m.gguf"
MODEL_FILENAME = "qwen2.5-1.5b-q4.gguf"

def download_model():
    """Скачивает модель с прогресс-баром в консоли."""
    dest_path = MODELS_DIR / MODEL_FILENAME
    if dest_path.exists():
        print(f"[*] Модель уже скачана: {dest_path}")
        return

    print(f"[*] Скачивание модели Qwen 1.5B (~1 ГБ)...")
    print(f"    Источник: {MODEL_URL_1_5B}")
    
    def report_progress(block_num, block_size, total_size):
        read_so_far = block_num * block_size
        if total_size > 0:
            percent = read_so_far * 1e2 / total_size
            s = f"\r[+] Прогресс: {percent:.1f}% ({read_so_far // (1024*1024)} МБ / {total_size // (1024*1024)} МБ)"
            sys.stdout.write(s)
            sys.stdout.flush()

    try:
        urllib.request.urlretrieve(MODEL_URL_1_5B, dest_path, reporthook=report_progress)
        print(f"\n[+] Модель успешно скачана в {dest_path}")
    except Exception as e:
        print(f"\n[-] Ошибка скачивания: {e}")
        if dest_path.exists():
            dest_path.unlink() # Удаляем битый файл

def remove_model():
    dest_path = MODELS_DIR / MODEL_FILENAME
    if dest_path.exists():
        dest_path.unlink()
        print("[+] Модель удалена.")
    else:
        print("[-] Модель не найдена.")

def model_status():
    dest_path = MODELS_DIR / MODEL_FILENAME
    if dest_path.exists():
        size_mb = dest_path.stat().st_size / (1024 * 1024)
        print(f"[+] Модель загружена: {dest_path} ({size_mb:.1f} МБ)")
    else:
        print("[-] Модель не найдена. Используй 'impulse model --download 1.5b'")