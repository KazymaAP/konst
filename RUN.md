# 🚀 Инструкция по запуску Modular Bot Builder

## 📋 Требования

- **Python 3.10+**
- **Node.js 16+**
- **npm или yarn**
- **Git**
- **Redis** (для Celery)
- **SQLite3**

---

## 🔧 Установка и запуск

### Шаг 1: Подготовка проекта

```bash
cd D:\Proect\ModularBotBuilder
```

### Шаг 2: Настройка Backend (FastAPI)

```bash
cd backend

# Создать виртуальное окружение
python -m venv venv

# Активировать (Windows)
venv\Scripts\activate
# Или (Linux/Mac)
# source venv/bin/activate

# Установить зависимости
pip install -r requirements.txt

# Скопировать пример .env
copy .env.example .env
# Отредактируйте .env и добавьте:
# - TELEGRAM_BOT_TOKEN
# - YOOKASSA_SHOP_ID
# - YOOKASSA_API_KEY
# - JWT_SECRET
```

### Шаг 3: Инициализация БД

```bash
# Из папки backend
sqlite3 ..\data\bot.db < schema.sql
```

Или через Python:
```bash
python -c "import sqlite3; conn = sqlite3.connect('../data/bot.db'); conn.executescript(open('schema.sql').read()); conn.close()"
```

### Шаг 4: Запуск Redis (если используется Celery)

```bash
# Windows: установите Redis или используйте WSL
redis-server

# Или используйте Docker
docker run -d -p 6379:6379 redis:7
```

### Шаг 5: Запуск Celery Worker (в отдельном терминале)

```bash
cd backend
venv\Scripts\activate
celery -A backend.tasks worker --loglevel=info
```

### Шаг 6: Запуск FastAPI сервера

```bash
cd backend
venv\Scripts\activate
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

Backend доступен на: **http://localhost:8000**
API документация: **http://localhost:8000/docs**

---

### Шаг 7: Настройка Frontend (React)

В новом терминале:

```bash
cd frontend

# Установить зависимости
npm install

# Скопировать пример .env
copy .env.example .env
# Отредактируйте .env и добавьте:
# - VITE_API_URL=http://localhost:8000
# - VITE_BOT_TOKEN (если нужен)
```

### Шаг 8: Запуск Frontend

```bash
cd frontend
npm run dev
```

Frontend доступен на: **http://localhost:5173**

---

### Шаг 9: Настройка Bot Template (опционально)

```bash
cd bot_template

# Создать виртуальное окружение
python -m venv venv
venv\Scripts\activate

# Установить зависимости
pip install -r requirements.txt

# Скопировать пример .env
copy .env.example .env
# Добавьте BOT_TOKEN от @BotFather
```

### Шаг 10: Запуск Bot Template

```bash
cd bot_template
venv\Scripts\activate
python main.py
```

---

### Шаг 11: Запуск Shop Bot (витрины) - опционально

```bash
cd shop_bot

# Создать виртуальное окружение
python -m venv venv
venv\Scripts\activate

# Установить зависимости
pip install -r requirements.txt

# Скопировать пример .env
copy .env.example .env
# Добавьте:
# - SHOP_BOT_TOKEN от @BotFather
# - MINI_APP_URL=http://localhost:5173
# - API_URL=http://localhost:8000
```

```bash
cd shop_bot
venv\Scripts\activate
python main.py
```

---

## ✅ Проверка установки

### Проверить backend:
```bash
curl http://localhost:8000/health
# Должна вернуть 200 OK
```

### Проверить API документацию:
```
Откройте в браузере: http://localhost:8000/docs
```

### Проверить frontend:
```
Откройте в браузере: http://localhost:5173
```

### Проверить тесты:
```bash
cd backend
pytest tests/
```

---

## 🐳 Запуск через Docker (опционально)

```bash
# Если у вас есть docker-compose.yml
docker-compose up -d

# Просмотр логов
docker-compose logs -f
```

---

## 🔑 Переменные окружения (.env)

### Backend (.env)
```env
FASTAPI_ENV=development
DATABASE_URL=sqlite:///data.db
JWT_SECRET=your-super-secret-key-change-this

TELEGRAM_SHOP_BOT_TOKEN=your-shop-bot-token
TELEGRAM_BOT_TEMPLATE_TOKEN=placeholder

YOOKASSA_SHOP_ID=your-shop-id
YOOKASSA_API_KEY=your-api-key
YOOKASSA_RETURN_URL=http://localhost:5173/success

MINI_APP_URL=http://localhost:5173
API_URL=http://localhost:8000
CORS_ORIGINS=http://localhost:5173,http://localhost:3000

ADMIN_IDS=123456789,987654321

CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0
```

### Frontend (.env)
```env
VITE_API_URL=http://localhost:8000
VITE_BOT_TOKEN=your-bot-token
```

### Bot Template (.env)
```env
BOT_TOKEN=your-bot-token-from-botfather
API_URL=http://localhost:8000
DEBUG=True
```

---

## 📊 Структура папок после запуска

```
ModularBotBuilder/
├── data/
│   └── bot.db              # SQLite база данных (создаётся)
├── orders/
│   └── order_*/            # Готовые заказы (архивы)
├── backend/
│   ├── venv/              # Виртуальное окружение
│   ├── .env               # Переменные окружения
│   └── ...
├── frontend/
│   ├── node_modules/      # Зависимости
│   ├── .env               # Переменные окружения
│   └── ...
└── bot_template/
    ├── venv/              # Виртуальное окружение
    ├── .env               # Переменные окружения
    └── ...
```

---

## 🆘 Решение проблем

### Ошибка: "Module not found"
```bash
# Убедитесь что виртуальное окружение активировано
venv\Scripts\activate
pip install -r requirements.txt
```

### Ошибка: "Port already in use"
```bash
# Измените порт в команде запуска
uvicorn backend.main:app --port 8001
npm run dev -- --port 5174
```

### Redis не запускается
```bash
# Используйте Docker вместо локальной установки
docker run -d -p 6379:6379 redis:7
```

### БД ошибки
```bash
# Удалите старую БД и пересоздайте
del data\bot.db
python -c "import sqlite3; conn = sqlite3.connect('data/bot.db'); conn.executescript(open('backend/schema.sql').read()); conn.close()"
```

---

## 📝 Порты по умолчанию

| Сервис | Порт | URL |
|--------|------|-----|
| Backend (FastAPI) | 8000 | http://localhost:8000 |
| Frontend (React) | 5173 | http://localhost:5173 |
| Redis | 6379 | localhost:6379 |
| SQLite | - | data/bot.db |

---

## 🎯 Что дальше?

1. ✅ Установить все зависимости
2. ✅ Настроить переменные окружения
3. ✅ Запустить все сервисы
4. ✅ Проверить, что всё работает
5. 📚 Читайте README.md для полной документации
6. 🧪 Запустите тесты: `pytest backend/tests/`
7. 🚀 Развертайте на production

---

**Все файлы исправлены и готовы к использованию!**
