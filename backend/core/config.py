# backend/core/config.py
from pathlib import Path
import os

IMPULSE_HOME = Path(os.environ.get("IMPULSE_HOME", Path.home() / ".impulse"))
PROJECTS_DIR = IMPULSE_HOME / "projects"
MODELS_DIR = IMPULSE_HOME / "models"
CONFIG_FILE = IMPULSE_HOME / "config.json"

DEFAULT_PARALLEL = 3
DEFAULT_TIMEOUT = 30

# Создаем базовые папки при импорте
PROJECTS_DIR.mkdir(parents=True, exist_ok=True)
MODELS_DIR.mkdir(parents=True, exist_ok=True)