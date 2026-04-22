# 🤖 Modular Bot Builder — Конструктор Telegram-ботов

Полнофункциональная система для создания, управления и продажи кастомных Telegram-ботов, собранных из **100+ готовых модулей**.

## 🎯 Что это?

**Modular Bot Builder** — это платформа, которая позволяет:

✅ **Клиентам:**
- Выбирать из 100+ готовых модулей функционала
- Оплачивать заказ
- Получать готовый Telegram-бот за 5-10 минут
- Управлять своим ботом через админ-панель

✅ **Разработчикам:**
- Добавлять новые модули
- Масштабировать функционал
- Управлять заказами и партнёрами
- Анализировать статистику

## 📁 Структура проекта

```
ModularBotBuilder/
├── bot_template/              # Универсальный шаблон модульного бота
│   ├── main.py               # Главный файл с динамической загрузкой модулей
│   ├── config.py             # Конфигурация
│   ├── requirements.txt       # Зависимости Python
│   ├── .env.example          # Пример переменных окружения
│   ├── modules/              # 100+ модулей (каждый - отдельный файл)
│   │   ├── 00_template.py   # Шаблон для создания новых модулей
│   │   ├── 01_catalog.py    # Каталог услуг
│   │   ├── 02_history.py    # История заказов
│   │   ├── 03_profile.py    # Профиль пользователя
│   │   ├── 04_reviews.py    # Отзывы и рейтинги
│   │   └── ... (96 модулей)
│   └── utils/                # Общие утилиты
│       ├── __init__.py
│       ├── helpers.py        # Вспомогательные функции
│       ├── keyboards.py      # Клавиатуры Telegram
│       └── db.py             # Работа с базой данных
│
├── shop_bot/                  # Витрина-бот @YourShopBot
│   ├── main.py               # Главный файл витрины
│   ├── requirements.txt
│   └── .env.example
│
├── backend/                   # FastAPI Backend (бэкенд)
│   ├── main.py               # Точка входа приложения
│   ├── config.py             # Конфигурация
│   ├── requirements.txt
│   ├── routers/              # API роуты (endpoints)
│   ├── models/               # Pydantic модели
│   ├── services/             # Бизнес-логика
│   └── database/             # Работа с БД
│
├── frontend/                  # React Mini App
│   ├── vite.config.ts        # Конфигурация Vite
│   ├── tsconfig.json         # Конфигурация TypeScript
│   ├── package.json
│   ├── src/
│   │   ├── main.tsx          # Точка входа
│   │   ├── pages/            # Страницы приложения
│   │   ├── components/       # Компоненты React
│   │   ├── hooks/            # Custom hooks
│   │   ├── services/         # API клиент
│   │   ├── styles/           # Стили (Tailwind CSS)
│   │   └── types/            # TypeScript типы
│   └── public/               # Статичные файлы
│
├── builder/                   # Скрипт автоматической сборки ботов
│   ├── builder.py            # Основной скрипт сборки
│   ├── generate_modules.py   # Генератор модулей
│   └── requirements.txt
│
├── orders/                    # Папка для готовых заказов (архивы)
│   └── order_*/              # order_1, order_2, etc.
│
├── .env                       # Переменные окружения (создаётся вручную)
├── README.md                  # Этот файл
├── LICENSE                    # Лицензия
└── docker-compose.yml         # Docker Compose для локальной разработки (опционально)
```

## 🚀 Быстрый старт

### Требования

- Python 3.10+
- Node.js 16+
- pip, npm или yarn
- Git

### 1. Установка Backend (FastAPI)

```bash
# Переходим в папку backend
cd backend

# Создаём виртуальное окружение
python -m venv venv
source venv/bin/activate  # На Windows: venv\Scripts\activate

# Устанавливаем зависимости
pip install -r requirements.txt

# Создаём .env файл
cp .env.example .env
# Отредактируйте .env и добавьте свои данные

# Запускаем сервер
uvicorn main:app --reload
```

Backend будет доступен на `http://localhost:8000`

### 2. Установка Frontend (React Mini App)

```bash
# Переходим в папку frontend
cd frontend

# Устанавливаем зависимости
npm install

# Создаём .env файл
cp .env.example .env
# Отредактируйте .env

# Запускаем dev сервер
npm run dev
```

Frontend будет доступен на `http://localhost:5173`

### 3. Запуск Bot Template

```bash
# Переходим в папку bot_template
cd bot_template

# Устанавливаем зависимости
pip install -r requirements.txt

# Создаём .env файл
cp .env.example .env
# Добавьте BOT_TOKEN от @BotFather

# Запускаем бота
python main.py
```

### 4. Запуск витрина-бота

```bash
# Переходим в папку shop_bot
cd shop_bot

# Устанавливаем зависимости
pip install -r requirements.txt

# Создаём .env файл
cp .env.example .env
# Добавьте SHOP_BOT_TOKEN и MINI_APP_URL

# Запускаем витрину-бота
python main.py
```

## 📊 Архитектура системы

```
┌─────────────────────────────────────────────────────────────┐
│                    Пользователь                              │
└────────────────────────┬────────────────────────────────────┘
                         │
          ┌──────────────┴──────────────┐
          │                             │
    ┌─────▼──────┐           ┌─────────▼─────┐
    │ Витрина-бот│           │   Mini App    │
    │(@YourShop) │           │  (React)      │
    │  (aiogram) │           │  (Web)        │
    └─────┬──────┘           └────────┬──────┘
          │                           │
          │      FastAPI Backend      │
          │    (главный API)          │
          └───────────────┬───────────┘
                          │
          ┌───────────────┼───────────────┐
          │               │               │
    ┌─────▼─────┐ ┌──────▼──────┐ ┌────▼───────┐
    │  SQLite   │ │   ЮKassa    │ │   Builder  │
    │   (БД)    │ │  (платежи)  │ │ (сборка)   │
    └───────────┘ └─────────────┘ └────┬───────┘
                                        │
                         ┌──────────────▼──────────┐
                         │ Bot Template            │
                         │ (папка с 100 модулей)   │
                         │                         │
                         │ Готовый бот клиента    │
                         └─────────────────────────┘
```

## 🔌 API Эндпоинты

### Каталог и заказы

```
POST   /api/catalog          - Получить каталог модулей
POST   /api/order            - Создать заказ
GET    /api/orders/my        - История заказов пользователя
POST   /api/payment/create   - Создать платёж (ЮKassa)
POST   /api/payment/webhook  - Webhook для ЮKassa
```

### Профиль и партнёры

```
GET    /api/user/profile     - Профиль пользователя
GET    /api/partner/info     - Информация о партнёре
POST   /api/partner/withdraw - Запросить вывод денег
```

### Администратор

```
GET    /api/admin/orders     - Все заказы (защита по ID)
POST   /api/admin/order/*/status - Изменить статус заказа
GET    /api/admin/analytics  - Аналитика
POST   /api/admin/module     - Редактировать модуль
GET    /api/admin/faq        - Управление FAQ
```

## 📦 Модули (100+)

Каждый модуль — это отдельный файл Python в папке `bot_template/modules/`.

### Структура модуля

```python
"""
МОДУЛЬ: Название модуля
Описание функционала
"""

from aiogram import Router
from utils import DatabaseManager

router = Router()
db = None
config = None
bot = None

def init_module(database, cfg, bot_instance):
    """Инициализирует модуль при запуске бота"""
    global db, config, bot
    db = database
    config = cfg
    bot = bot_instance

@router.message(Command("command"))
async def handler(message: Message):
    """Обработчик сообщений"""
    pass

@router.callback_query(F.data == "callback")
async def callback(query: CallbackQuery):
    """Обработчик callbacks"""
    pass
```

### Доступные модули

**Каталоги категорий (10):**
- Салоны красоты (8 модулей)
- Кафе и рестораны (8 модулей)
- Фитнес и спорт (8 модулей)
- Парикмахерские (8 модулей)
- Такси и доставка (8 модулей)
- Гостинично-ресторанный (8 модулей)
- Услуги груминга (8 модулей)
- Консультирование (15 модулей)
- Развлечения (15 модулей)
- Фотостудии и фотографы (14 модулей)

**Итого: 100 модулей**

## 💰 Прайсинг

- **Базовый пакет** (3-5 модулей): 3000₽
- **Стандартный пакет** (5-10 модулей): 5000₽
- **Премиум пакет** (10+ модулей): 10000₽+

Скидки:
- 3-4 модуля: -10%
- 5+ модулей: -20%

## 🔒 Безопасность

✅ Проверка `initData` из Telegram WebApp  
✅ JWT токены для API  
✅ CORS настройки  
✅ SQL injection защита (ORM)  
✅ Rate limiting для API  
✅ Валидация входных данных (Pydantic)  

## 📝 Переменные окружения

Основной файл `.env`:

```env
# Backend
FASTAPI_ENV=development
DATABASE_URL=sqlite:///data.db
JWT_SECRET=your-secret-key-here
CORS_ORIGINS=http://localhost:5173,https://yourdomain.com

# Telegram
SHOP_BOT_TOKEN=your-shop-bot-token
BOT_TEMPLATE_TOKEN=placeholder  # Будет заменён при сборке

# ЮKassa
YOOKASSA_SHOP_ID=your-shop-id
YOOKASSA_API_KEY=your-api-key
YOOKASSA_RETURN_URL=https://yourdomain.com/payment/success

# Mini App
MINI_APP_URL=https://yourdomain.com
API_URL=https://api.yourdomain.com

# Admin
ADMIN_IDS=123456789,987654321
```

## 🛠️ Разработка

### Добавление нового модуля

1. Создайте файл `bot_template/modules/XX_module_name.py`
2. Определите `router` (aiogram Router)
3. Добавьте функцию `init_module(db, config, bot)`
4. Модуль автоматически загрузится при следующем старте

### Запуск тестов

```bash
cd backend
pytest tests/

cd frontend
npm test
```

### Docker (опционально)

```bash
# Запуск всего проекта в Docker
docker-compose up -d

# Проверка логов
docker-compose logs -f
```

## 📚 Документация

- **[Backend API](./backend/README.md)** — Документация FastAPI
- **[Frontend](./frontend/README.md)** — React приложение
- **[Bot Template](./bot_template/README.md)** — Шаблон бота
- **[Builder](./builder/README.md)** — Скрипт сборки

## 🎓 Примеры использования

### Пример 1: Создание собственного модуля

```python
# modules/05_custom_feature.py
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery

router = Router()

@router.message(F.text == "Моя функция")
async def my_feature(message: Message):
    await message.answer("Это моя кастомная функция!")
```

### Пример 2: Интеграция с внешним API

```python
# modules/06_weather.py
import aiohttp
from aiogram import Router
from aiogram.types import Message

router = Router()

@router.message(F.text.startswith("/weather"))
async def weather(message: Message):
    async with aiohttp.ClientSession() as session:
        async with session.get('https://api.weather.example.com') as resp:
            data = await resp.json()
            await message.answer(f"Погода: {data['temp']}°C")
```

## 🐛 Troubleshooting

### Бот не запускается
- Проверьте `BOT_TOKEN` в `.env`
- Убедитесь, что все зависимости установлены: `pip install -r requirements.txt`

### Mini App не загружается
- Проверьте `MINI_APP_URL`
- Убедитесь, что URL доступен извне
- Посмотрите консоль браузера (DevTools)

### Ошибки БД
- Удалите `data.db` и запустите заново
- Проверьте права доступа на папку `data/`

## 📞 Поддержка

- **Email:** support@example.com
- **Telegram:** @support
- **GitHub Issues:** https://github.com/yourname/modular-bot-builder/issues

## 📄 Лицензия

Проект распространяется под лицензией MIT. Подробнее в файле [LICENSE](./LICENSE).

## 🤝 Вклад

Мы приветствуем вклад в развитие проекта!

1. Fork репозиторий
2. Создайте ветку для вашей функции (`git checkout -b feature/amazing-feature`)
3. Commit изменения (`git commit -m 'Add amazing feature'`)
4. Push в ветку (`git push origin feature/amazing-feature`)
5. Откройте Pull Request

## ✨ Благодарности

Спасибо всем контрибьюторам и пользователям проекта!

---

**Made with ❤️ by [Your Name/Company]**

**Last Updated:** 2026-04-18
