#!/usr/bin/env python3
"""
Скрипт для инициализации и запуска всех компонентов ModularBotBuilder
"""

import subprocess
import sys
from pathlib import Path

def run_command(cmd, cwd=None, description=None):
    """Запустить команду и вывести результат"""
    if description:
        print(f"\n{'='*60}")
        print(f"🚀 {description}")
        print(f"{'='*60}\n")
    
    try:
        result = subprocess.run(cmd, cwd=cwd, shell=True, capture_output=True, text=True)
        if result.stdout:
            print(result.stdout)
        if result.stderr:
            print(result.stderr)
        return result.returncode == 0
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        return False

def init_backend():
    """Инициализировать backend"""
    backend_dir = "backend"
    
    # Установить зависимости
    if not run_command(
        f"{sys.executable} -m pip install -r requirements.txt",
        cwd=backend_dir,
        description="Установка зависимостей Backend"
    ):
        return False
    
    # Инициализировать БД
    if not run_command(
        f"{sys.executable} seed_modules.py",
        cwd=backend_dir,
        description="Инициализация БД и загрузка модулей"
    ):
        return False
    
    return True

def init_frontend():
    """Инициализировать frontend"""
    frontend_dir = "frontend"
    
    # Установить зависимости npm
    if not run_command(
        "npm install",
        cwd=frontend_dir,
        description="Установка зависимостей Frontend"
    ):
        return False
    
    return True

def start_backend():
    """Запустить backend сервер"""
    print("\n" + "="*60)
    print("🔧 Backend запущен на http://localhost:8000")
    print("   API Docs: http://localhost:8000/docs")
    print("="*60 + "\n")
    
    run_command(
        f"{sys.executable} -m uvicorn main:app --reload --host 0.0.0.0 --port 8000",
        cwd="backend"
    )

def start_frontend():
    """Запустить frontend (dev server)"""
    print("\n" + "="*60)
    print("⚛️  Frontend запущен на http://localhost:5173")
    print("="*60 + "\n")
    
    run_command(
        "npm run dev",
        cwd="frontend"
    )

def main():
    """Главная функция"""
    print("""
    ╔═══════════════════════════════════════════════════════╗
    ║   ModularBotBuilder - Инициализация проекта           ║
    ╚═══════════════════════════════════════════════════════╝
    """)
    
    # Проверить структуру
    required_dirs = ['backend', 'frontend', 'bot_template', 'builder', 'shop_bot']
    for dir_name in required_dirs:
        if not Path(dir_name).exists():
            print(f"❌ Папка '{dir_name}' не найдена!")
            return False
    
    print("✅ Структура проекта корректна\n")
    
    # Инициализация
    print("📦 Инициализация Backend...")
    if not init_backend():
        print("❌ Ошибка инициализации Backend")
        return False
    
    print("✅ Backend готов\n")
    
    print("📦 Инициализация Frontend...")
    if not init_frontend():
        print("❌ Ошибка инициализации Frontend")
        # Не критично
    
    print("✅ Frontend готов\n")
    
    # Выбор что запустить
    print("""
    Выберите что запустить:
    1. Backend сервер (http://localhost:8000)
    2. Frontend dev сервер (http://localhost:5173)
    3. Оба (требуется 2 терминала)
    4. Выход
    """)
    
    choice = input("Ваш выбор (1-4): ").strip()
    
    if choice == "1":
        start_backend()
    elif choice == "2":
        start_frontend()
    elif choice == "3":
        print("\n⚠️  Откройте второй терминал и запустите:")
        print("   python run.py")
        print("   Затем выберите вариант 2\n")
        start_backend()
    else:
        print("Выход")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 До свидания!")
        sys.exit(0)
