"""
Vercel Serverless Handler для FastAPI
Этот файл позволяет развернуть backend на Vercel как serverless function
"""

import sys
from pathlib import Path

# Добавляем папку backend в path
backend_path = Path(__file__).parent.parent / "backend"
sys.path.insert(0, str(backend_path))

try:
    # Импортируем FastAPI приложение
    import sys
    from pathlib import Path
    sys_path = str(Path(__file__).parent.parent / "backend")
    if sys_path not in sys.path:
        sys.path.insert(0, sys_path)
    from main import app as fastapi_app  # type: ignore  # noqa: E402
    app = fastapi_app
except ImportError as e:
    # Fallback если main.py не найден
    from fastapi import FastAPI
    app = FastAPI()
    @app.get("/health")
    async def health():
        return {"status": "ok"}
