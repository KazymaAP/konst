-- ════════════════════════════════════════════════════════════════════════════════
-- MODULAR BOT BUILDER - SQL SCHEMA
-- База данных для управления заказами, платежами, партнёрами и аналитикой
-- ════════════════════════════════════════════════════════════════════════════════

-- ════════════════════════════════════════════════════════════════════════════════
-- 1. ПОЛЬЗОВАТЕЛИ
-- ════════════════════════════════════════════════════════════════════════════════

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    telegram_id INTEGER UNIQUE NOT NULL,
    first_name TEXT NOT NULL,
    username TEXT,
    is_admin INTEGER DEFAULT 0,
    is_partner INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_users_telegram_id ON users(telegram_id);
CREATE INDEX idx_users_is_admin ON users(is_admin);

-- ════════════════════════════════════════════════════════════════════════════════
-- 2. МОДУЛИ (ФУНКЦИОНАЛ БОТОВ)
-- ════════════════════════════════════════════════════════════════════════════════

CREATE TABLE IF NOT EXISTS modules (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    category TEXT NOT NULL,
    description TEXT,
    price REAL NOT NULL DEFAULT 0,
    active INTEGER DEFAULT 1,
    file_name TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_modules_category ON modules(category);
CREATE INDEX idx_modules_active ON modules(active);

-- ════════════════════════════════════════════════════════════════════════════════
-- 3. ЗАКАЗЫ
-- ════════════════════════════════════════════════════════════════════════════════

CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    business_name TEXT NOT NULL,
    contact_telegram TEXT NOT NULL,
    bot_token TEXT NOT NULL,
    modules TEXT NOT NULL,  -- JSON массив ID модулей: [1,2,3,...]
    total_price REAL NOT NULL,
    discount_percent REAL DEFAULT 0,
    final_price REAL NOT NULL,
    status TEXT DEFAULT 'pending',  -- pending, paid, building, completed, failed
    partner_id INTEGER,  -- кто пригласил этого клиента
    zip_file_url TEXT,  -- ссылка на скачивание
    zip_file_path TEXT,  -- путь на сервере
    wishes TEXT,  -- пожелания клиента
    error_message TEXT,  -- ошибка при сборке (если была)
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (partner_id) REFERENCES partners(id)
);

CREATE INDEX idx_orders_user_id ON orders(user_id);
CREATE INDEX idx_orders_status ON orders(status);
CREATE INDEX idx_orders_partner_id ON orders(partner_id);
CREATE INDEX idx_orders_created_at ON orders(created_at);

-- ════════════════════════════════════════════════════════════════════════════════
-- 4. ПЛАТЕЖИ (ИНТЕГРАЦИЯ ЮKASSA)
-- ════════════════════════════════════════════════════════════════════════════════

CREATE TABLE IF NOT EXISTS payments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL,
    yookassa_id TEXT UNIQUE,  -- ID платежа в ЮKassa
    amount REAL NOT NULL,
    status TEXT DEFAULT 'pending',  -- pending, succeeded, failed, cancelled
    payment_method TEXT,  -- card, yandex_wallet, etc.
    confirmation_url TEXT,  -- ссылка для оплаты
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (order_id) REFERENCES orders(id)
);

CREATE INDEX idx_payments_order_id ON payments(order_id);
CREATE INDEX idx_payments_yookassa_id ON payments(yookassa_id);
CREATE INDEX idx_payments_status ON payments(status);

-- ════════════════════════════════════════════════════════════════════════════════
-- 5. ПАРТНЁРЫ (РЕФЕРАЛЬНАЯ СИСТЕМА)
-- ════════════════════════════════════════════════════════════════════════════════

CREATE TABLE IF NOT EXISTS partners (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL UNIQUE,
    telegram_id INTEGER NOT NULL UNIQUE,
    name TEXT NOT NULL,
    commission_percent REAL DEFAULT 10,  -- комиссия от каждого заказа
    balance REAL DEFAULT 0,  -- текущий баланс (не выплачено)
    referral_code TEXT UNIQUE,  -- уникальный реф-код
    referral_link TEXT,  -- ссылка с реф-кодом
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE INDEX idx_partners_user_id ON partners(user_id);
CREATE INDEX idx_partners_referral_code ON partners(referral_code);

-- ════════════════════════════════════════════════════════════════════════════════
-- 6. НАЧИСЛЕНИЯ ПАРТНЁРАМ
-- ════════════════════════════════════════════════════════════════════════════════

CREATE TABLE IF NOT EXISTS partner_earnings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    partner_id INTEGER NOT NULL,
    order_id INTEGER NOT NULL,
    amount REAL NOT NULL,
    status TEXT DEFAULT 'pending',  -- pending, withdrawn, cancelled
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (partner_id) REFERENCES partners(id),
    FOREIGN KEY (order_id) REFERENCES orders(id)
);

CREATE INDEX idx_partner_earnings_partner_id ON partner_earnings(partner_id);
CREATE INDEX idx_partner_earnings_status ON partner_earnings(status);

-- ════════════════════════════════════════════════════════════════════════════════
-- 7. ПРОМОКОДЫ
-- ════════════════════════════════════════════════════════════════════════════════

CREATE TABLE IF NOT EXISTS promocodes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT UNIQUE NOT NULL,
    discount_percent REAL NOT NULL,
    max_uses INTEGER,  -- NULL = неограниченно
    used_count INTEGER DEFAULT 0,
    is_active INTEGER DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP
);

CREATE INDEX idx_promocodes_code ON promocodes(code);
CREATE INDEX idx_promocodes_is_active ON promocodes(is_active);

-- ════════════════════════════════════════════════════════════════════════════════
-- 8. FAQ (БАЗА ЗНАНИЙ)
-- ════════════════════════════════════════════════════════════════════════════════

CREATE TABLE IF NOT EXISTS faq (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    category TEXT NOT NULL,
    question TEXT NOT NULL,
    answer TEXT NOT NULL,
    is_active INTEGER DEFAULT 1,
    order_index INTEGER DEFAULT 0,  -- для сортировки
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_faq_category ON faq(category);
CREATE INDEX idx_faq_is_active ON faq(is_active);

-- ════════════════════════════════════════════════════════════════════════════════
-- 9. ВЫПЛАТЫ ПАРТНЁРАМ
-- ════════════════════════════════════════════════════════════════════════════════

CREATE TABLE IF NOT EXISTS withdrawals (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    partner_id INTEGER NOT NULL,
    amount REAL NOT NULL,
    status TEXT DEFAULT 'pending',  -- pending, approved, paid, rejected
    payment_method TEXT,  -- telegram_stars, bank_transfer, etc.
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    paid_at TIMESTAMP,
    FOREIGN KEY (partner_id) REFERENCES partners(id)
);

CREATE INDEX idx_withdrawals_partner_id ON withdrawals(partner_id);
CREATE INDEX idx_withdrawals_status ON withdrawals(status);

-- ════════════════════════════════════════════════════════════════════════════════
-- 10. ЛОГИРОВАНИЕ (для аналитики)
-- ════════════════════════════════════════════════════════════════════════════════

CREATE TABLE IF NOT EXISTS analytics_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    event_type TEXT NOT NULL,  -- order_created, order_paid, module_viewed, etc.
    event_data TEXT,  -- JSON с деталями события
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE INDEX idx_analytics_events_type ON analytics_events(event_type);
CREATE INDEX idx_analytics_events_created_at ON analytics_events(created_at);

-- ════════════════════════════════════════════════════════════════════════════════
-- 11. МОДУЛИ ЗАКАЗОВ (нормализованное хранилище модулей для каждого заказа)
-- ════════════════════════════════════════════════════════════════════════════════

CREATE TABLE IF NOT EXISTS order_modules (
    order_id INTEGER NOT NULL,
    module_id INTEGER NOT NULL,
    PRIMARY KEY (order_id, module_id),
    FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
    FOREIGN KEY (module_id) REFERENCES modules(id)
);

CREATE INDEX idx_order_modules_module_id ON order_modules(module_id);

-- ════════════════════════════════════════════════════════════════════════════════
-- ПРЕДСТАВЛЕНИЯ (VIEWS)
-- ════════════════════════════════════════════════════════════════════════════════

-- Статистика заказов по дням
CREATE VIEW IF NOT EXISTS daily_orders_stats AS
SELECT 
    DATE(created_at) as date,
    COUNT(*) as total_orders,
    COUNT(CASE WHEN status = 'paid' THEN 1 END) as paid_orders,
    SUM(CASE WHEN status = 'paid' THEN final_price ELSE 0 END) as daily_revenue
FROM orders
GROUP BY DATE(created_at);

-- Статистика по модулям (используя нормализованную таблицу order_modules)
CREATE VIEW IF NOT EXISTS module_sales_stats AS
SELECT 
    m.id,
    m.name,
    m.category,
    COUNT(DISTINCT om.order_id) as times_ordered,
    SUM(CASE WHEN o.status IN ('paid', 'completed') THEN 1 ELSE 0 END) as paid_times,
    m.price * SUM(CASE WHEN o.status IN ('paid', 'completed') THEN 1 ELSE 0 END) as total_revenue
FROM modules m
LEFT JOIN order_modules om ON m.id = om.module_id
LEFT JOIN orders o ON om.order_id = o.id
GROUP BY m.id;

-- ════════════════════════════════════════════════════════════════════════════════
-- ИНИЦИАЛИЗАЦИЯ ДАННЫХ (если БД новая)
-- ════════════════════════════════════════════════════════════════════════════════

-- Используется в отдельном скрипте seed.py
-- Сюда будут вставлены 100 модулей с ценами и категориями
