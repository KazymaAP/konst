-- Schema for ModularBotBuilder API (SQLite)
-- Users
CREATE TABLE IF NOT EXISTS users (
  user_id INTEGER PRIMARY KEY AUTOINCREMENT,
  telegram_id INTEGER,
  username TEXT,
  first_name TEXT,
  last_name TEXT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  is_blocked INTEGER DEFAULT 0,
  is_admin INTEGER DEFAULT 0
);

-- Logs
CREATE TABLE IF NOT EXISTS logs (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER,
  action TEXT,
  data TEXT,
  timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users (user_id)
);

-- Data (JSON storage)
CREATE TABLE IF NOT EXISTS data (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  key TEXT UNIQUE,
  value TEXT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Modules catalog
CREATE TABLE IF NOT EXISTS modules (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT,
  category TEXT,
  description TEXT,
  price REAL,
  file_name TEXT,
  active INTEGER DEFAULT 1
);

-- Orders
CREATE TABLE IF NOT EXISTS orders (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER,
  business_name TEXT,
  contact_telegram TEXT,
  bot_token TEXT,
  modules TEXT,
  total_price REAL,
  discount_percent REAL,
  final_price REAL,
  wishes TEXT,
  partner_id INTEGER,
  status TEXT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  zip_file_url TEXT,
  FOREIGN KEY (user_id) REFERENCES users (user_id)
);

-- Order modules (many-to-many)
CREATE TABLE IF NOT EXISTS order_modules (
  order_id INTEGER,
  module_id INTEGER,
  PRIMARY KEY (order_id, module_id),
  FOREIGN KEY (order_id) REFERENCES orders (id),
  FOREIGN KEY (module_id) REFERENCES modules (id)
);

-- Payments
CREATE TABLE IF NOT EXISTS payments (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  order_id INTEGER,
  amount REAL,
  status TEXT,
  yookassa_id TEXT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (order_id) REFERENCES orders (id)
);

-- Partners
CREATE TABLE IF NOT EXISTS partners (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER,
  telegram_id INTEGER,
  name TEXT,
  balance REAL DEFAULT 0,
  commission_percent REAL,
  referral_code TEXT,
  FOREIGN KEY (user_id) REFERENCES users (user_id)
);

-- Partner earnings
CREATE TABLE IF NOT EXISTS partner_earnings (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  partner_id INTEGER,
  order_id INTEGER,
  amount REAL,
  status TEXT,
  FOREIGN KEY (partner_id) REFERENCES partners (id),
  FOREIGN KEY (order_id) REFERENCES orders (id)
);

-- Partner withdrawals (new table)
CREATE TABLE IF NOT EXISTS partner_withdrawals (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  partner_id INTEGER,
  amount REAL,
  payment_method TEXT,
  status TEXT DEFAULT 'pending',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  processed_at TIMESTAMP,
  FOREIGN KEY (partner_id) REFERENCES partners (id)
);

-- Promocodes
CREATE TABLE IF NOT EXISTS promocodes (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  code TEXT,
  discount_percent REAL,
  max_uses INTEGER,
  is_active INTEGER,
  expires_at TEXT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- FAQ
CREATE TABLE IF NOT EXISTS faq (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  category TEXT,
  is_active INTEGER DEFAULT 1,
  question TEXT,
  answer TEXT,
  order_index INTEGER
);
