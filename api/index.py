"""
Vercel Serverless Handler для FastAPI
Этот файл позволяет развернуть backend на Vercel как serverless function
"""

import sys
from pathlib import Path

# Добавляем папку backend в path
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

# Импортируем FastAPI приложение
from main import app as fastapi_app  # noqa: E402

# Экспортируем для Vercel
app = fastapi_app
