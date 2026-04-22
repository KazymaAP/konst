"""
Менеджер базы данных SQLite
"""

import aiosqlite
import json
from datetime import datetime
from typing import Optional, List, Dict, Any
from pathlib import Path


class DatabaseManager:
    """
    Асинхронный менеджер работы с SQLite БД
    """
    
    def __init__(self, db_path: str = "data/bot.db"):
        """
        Инициализирует менеджер БД
        
        Args:
            db_path: Путь к файлу БД
        """
        self.db_path = db_path
        self.connection: Optional[aiosqlite.Connection] = None
        
        # Создаём папку если её нет
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    
    async def init_db(self) -> None:
        """Инициализирует БД и создаёт таблицы"""
        self.connection = await aiosqlite.connect(self.db_path)
        await self.connection.execute("PRAGMA foreign_keys = ON")
        await self._create_tables()
        await self.connection.commit()
    
    async def _create_tables(self) -> None:
        """Создаёт базовые таблицы"""
        cursor = self.connection.cursor()
        
        # Таблица пользователей
        await cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                first_name TEXT,
                last_name TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                is_blocked INTEGER DEFAULT 0
            )
        """)
        
        # Таблица логов действий
        await cursor.execute("""
            CREATE TABLE IF NOT EXISTS logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                action TEXT,
                data TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (user_id)
            )
        """)
        
        # Таблица данных (для хранения JSON)
        await cursor.execute("""
            CREATE TABLE IF NOT EXISTS data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                key TEXT UNIQUE,
                value TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
    
    async def close(self) -> None:
        """Закрывает подключение к БД"""
        if self.connection:
            await self.connection.close()
    
    # ============ ПОЛЬЗОВАТЕЛИ ============
    
    async def add_user(
        self,
        user_id: int,
        username: Optional[str] = None,
        first_name: Optional[str] = None,
        last_name: Optional[str] = None
    ) -> bool:
        """
        Добавляет или обновляет пользователя
        
        Args:
            user_id: ID пользователя
            username: Имя пользователя
            first_name: Имя
            last_name: Фамилия
        
        Returns:
            True если пользователь новый
        """
        cursor = self.connection.cursor()
        
        # Проверяем, существует ли пользователь
        await cursor.execute("SELECT user_id FROM users WHERE user_id = ?", (user_id,))
        exists = await cursor.fetchone()
        
        if exists:
            # Обновляем
            await cursor.execute("""
                UPDATE users SET last_seen = CURRENT_TIMESTAMP WHERE user_id = ?
            """, (user_id,))
            await self.connection.commit()
            return False
        else:
            # Вставляем нового
            await cursor.execute("""
                INSERT INTO users (user_id, username, first_name, last_name)
                VALUES (?, ?, ?, ?)
            """, (user_id, username, first_name, last_name))
            await self.connection.commit()
            return True
    
    async def get_user(self, user_id: int) -> Optional[Dict[str, Any]]:
        """Получает данные пользователя"""
        cursor = self.connection.cursor()
        await cursor.execute("""
            SELECT user_id, username, first_name, last_name, created_at, last_seen, is_blocked
            FROM users WHERE user_id = ?
        """, (user_id,))
        row = await cursor.fetchone()
        
        if row:
            return {
                'user_id': row[0],
                'username': row[1],
                'first_name': row[2],
                'last_name': row[3],
                'created_at': row[4],
                'last_seen': row[5],
                'is_blocked': row[6]
            }
        return None
    
    async def get_all_users(self, exclude_blocked: bool = True) -> List[Dict[str, Any]]:
        """
        Получает список всех пользователей
        
        Args:
            exclude_blocked: Исключить заблокированных
        
        Returns:
            Список пользователей
        """
        cursor = self.connection.cursor()
        query = "SELECT user_id, username, first_name, last_name, created_at FROM users"
        
        if exclude_blocked:
            query += " WHERE is_blocked = 0"
        
        await cursor.execute(query)
        rows = await cursor.fetchall()
        
        return [
            {
                'user_id': row[0],
                'username': row[1],
                'first_name': row[2],
                'last_name': row[3],
                'created_at': row[4]
            }
            for row in rows
        ]
    
    async def block_user(self, user_id: int) -> None:
        """Блокирует пользователя"""
        cursor = self.connection.cursor()
        await cursor.execute("UPDATE users SET is_blocked = 1 WHERE user_id = ?", (user_id,))
        await self.connection.commit()
    
    async def unblock_user(self, user_id: int) -> None:
        """Разблокирует пользователя"""
        cursor = self.connection.cursor()
        await cursor.execute("UPDATE users SET is_blocked = 0 WHERE user_id = ?", (user_id,))
        await self.connection.commit()
    
    # ============ ЛОГИРОВАНИЕ ============
    
    async def log_action(
        self,
        user_id: int,
        action: str,
        data: Optional[Dict[str, Any]] = None
    ) -> None:
        """
        Логирует действие пользователя
        
        Args:
            user_id: ID пользователя
            action: Тип действия
            data: Дополнительные данные
        """
        cursor = self.connection.cursor()
        data_json = json.dumps(data) if data else None
        
        await cursor.execute("""
            INSERT INTO logs (user_id, action, data)
            VALUES (?, ?, ?)
        """, (user_id, action, data_json))
        await self.connection.commit()
    
    async def get_user_logs(self, user_id: int, limit: int = 100) -> List[Dict[str, Any]]:
        """
        Получает логи действий пользователя
        
        Args:
            user_id: ID пользователя
            limit: Максимальное количество записей
        
        Returns:
            Список логов
        """
        cursor = self.connection.cursor()
        await cursor.execute("""
            SELECT id, action, data, timestamp FROM logs
            WHERE user_id = ?
            ORDER BY timestamp DESC
            LIMIT ?
        """, (user_id, limit))
        
        rows = await cursor.fetchall()
        return [
            {
                'id': row[0],
                'action': row[1],
                'data': json.loads(row[2]) if row[2] else None,
                'timestamp': row[3]
            }
            for row in rows
        ]
    
    # ============ ХРАНИЛИЩЕ ДАННЫХ ============
    
    async def set_data(self, key: str, value: Any) -> None:
        """
        Сохраняет данные в хранилище
        
        Args:
            key: Ключ
            value: Значение (будет преобразовано в JSON)
        """
        cursor = self.connection.cursor()
        value_json = json.dumps(value) if not isinstance(value, str) else value
        
        await cursor.execute("""
            INSERT OR REPLACE INTO data (key, value, updated_at)
            VALUES (?, ?, CURRENT_TIMESTAMP)
        """, (key, value_json))
        await self.connection.commit()
    
    async def get_data(self, key: str, default: Any = None) -> Any:
        """
        Получает данные из хранилища
        
        Args:
            key: Ключ
            default: Значение по умолчанию
        
        Returns:
            Значение или default
        """
        cursor = self.connection.cursor()
        await cursor.execute("SELECT value FROM data WHERE key = ?", (key,))
        row = await cursor.fetchone()
        
        if row:
            try:
                return json.loads(row[0])
            except:
                return row[0]
        return default
    
    async def delete_data(self, key: str) -> None:
        """Удаляет данные из хранилища"""
        cursor = self.connection.cursor()
        await cursor.execute("DELETE FROM data WHERE key = ?", (key,))
        await self.connection.commit()
    
    async def get_user_count(self) -> int:
        """Получает количество пользователей"""
        cursor = self.connection.cursor()
        await cursor.execute("SELECT COUNT(*) FROM users WHERE is_blocked = 0")
        row = await cursor.fetchone()
        return row[0] if row else 0
    
    async def execute(self, sql: str, params: tuple = ()) -> None:
        """
        Выполняет SQL запрос
        
        Args:
            sql: SQL запрос
            params: Параметры запроса
        """
        cursor = self.connection.cursor()
        await cursor.execute(sql, params)
        await self.connection.commit()
    
    async def fetch_one(self, sql: str, params: tuple = ()) -> Optional[tuple]:
        """Получает одну строку результата"""
        cursor = self.connection.cursor()
        await cursor.execute(sql, params)
        return await cursor.fetchone()
    
    async def fetch_all(self, sql: str, params: tuple = ()) -> List[tuple]:
        """Получает все строки результата"""
        cursor = self.connection.cursor()
        await cursor.execute(sql, params)
        return await cursor.fetchall()
