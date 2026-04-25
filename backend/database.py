"""
Database операции для ModularBotBuilder
Все CRUD операции с БД
"""

import sqlite3
import json
from typing import List, Dict, Optional, Any
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class Database:
    """Класс для работы с БД"""
    
    def __init__(self, db_path: str) -> None:
        self.db_path = db_path
    
    def get_connection(self) -> sqlite3.Connection:
        """Получить подключение к БД"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _normalize_user(self, user_row: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Normalize user row to a stable dict with user_id and telegram_id"""
        if not user_row:
            return {}
        u: Dict[str, Any] = dict(user_row)
        # Ensure user_id alias
        if 'user_id' in u:
            u['id'] = u['user_id']
        if 'id' in u and 'user_id' not in u:
            u['user_id'] = u['id']
        # Normalize telegram_id to int if possible
        telegram_id = u.get('telegram_id')
        if isinstance(telegram_id, str) and telegram_id.isdigit():
            try:
                u['telegram_id'] = int(telegram_id)
            except Exception:
                pass
        return u
    
    # ============ USERS ============
    
    def get_or_create_user(self, telegram_id: int, first_name: str, username: Optional[str] = None) -> Dict[str, Any]:
        """Получить или создать пользователя"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            # Попробовать найти
            user = cursor.execute(
                "SELECT * FROM users WHERE telegram_id = ?",
                (telegram_id,)
            ).fetchone()
            
            if user:
                return self._normalize_user(dict(user))
            
            # Создать нового
            cursor.execute(
                """INSERT INTO users (telegram_id, first_name, username) 
                   VALUES (?, ?, ?)""",
                (telegram_id, first_name, username)
            )
            conn.commit()
            
            user = cursor.execute(
                "SELECT * FROM users WHERE telegram_id = ?",
                (telegram_id,)
            ).fetchone()
            return self._normalize_user(dict(user))
        finally:
            conn.close()
    
    def set_admin(self, user_id: int, is_admin: bool = True):
        """Установить админа"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute(
                "UPDATE users SET is_admin = ? WHERE user_id = ?",
                (1 if is_admin else 0, user_id)
            )
            conn.commit()
        finally:
            conn.close()
    
    # ============ MODULES ============
    
    def get_all_modules(self, category: Optional[str] = None, search: Optional[str] = None) -> List[Dict[str, Any]]:
        """Получить все модули с фильтрами"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            query = "SELECT * FROM modules WHERE active = 1"
            params = []
            
            if category:
                query += " AND category = ?"
                params.append(category)
            
            if search:
                query += " AND (name LIKE ? OR description LIKE ?)"
                search_term = f"%{search}%"
                params.extend([search_term, search_term])
            
            query += " ORDER BY category, name"
            
            rows = cursor.execute(query, params).fetchall()
            return [dict(row) for row in rows]
        finally:
            conn.close()
    
    def get_module(self, module_id: int) -> Optional[Dict[str, Any]]:
        """Получить модуль по ID"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            row = cursor.execute(
                "SELECT * FROM modules WHERE id = ? AND active = 1",
                (module_id,)
            ).fetchone()
            return dict(row) if row else None
        finally:
            conn.close()
    
    def seed_modules(self, modules: List[Dict[str, Any]]) -> None:
        """Загрузить модули в БД"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            # Очистить старые
            cursor.execute("DELETE FROM modules")
            
            # Вставить новые
            for mod in modules:
                cursor.execute(
                    """INSERT INTO modules (name, category, description, price, file_name, active)
                       VALUES (?, ?, ?, ?, ?, 1)""",
                    (mod.get('name'), mod.get('category'), mod.get('description'), 
                     mod.get('price'), mod.get('file_name') or '',)
                )
            
            conn.commit()
            logger.info(f"✅ Загружено {len(modules)} модулей")
        except Exception as e:
            logger.error(f"❌ Ошибка загрузки модулей: {e}")
            conn.rollback()
        finally:
            conn.close()
    
    # ============ ORDERS ============
    
    def create_order(self, user_id: int, business_name: str, contact_telegram: str,
                     bot_token: str, module_ids: List[int], total_price: float,
                     discount_percent: float = 0, wishes: Optional[str] = None,
                     partner_id: Optional[int] = None) -> Dict[str, Any]:
        """Создать новый заказ"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            final_price = total_price * (1 - discount_percent / 100)
            
            cursor.execute(
                """INSERT INTO orders 
                   (user_id, business_name, contact_telegram, bot_token, modules, 
                    total_price, discount_percent, final_price, wishes, partner_id, status)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'pending')""",
                (user_id, business_name, contact_telegram, bot_token,
                 json.dumps(module_ids), total_price, discount_percent, final_price,
                 wishes, partner_id)
            )
            conn.commit()
            
            order_id = cursor.lastrowid
            
            # Добавить модули в order_modules таблицу
            for module_id in module_ids:
                cursor.execute(
                    "INSERT INTO order_modules (order_id, module_id) VALUES (?, ?)",
                    (order_id, module_id)
                )
            conn.commit()
            
            order = cursor.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
            return dict(order)
        finally:
            conn.close()
    
    def get_order(self, order_id: int) -> Optional[Dict[str, Any]]:
        """Получить заказ по ID"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            row = cursor.execute(
                "SELECT * FROM orders WHERE id = ?",
                (order_id,)
            ).fetchone()
            return dict(row) if row else None
        finally:
            conn.close()
    
    def get_user_orders(self, user_id: int) -> List[Dict[str, Any]]:
        """Получить заказы пользователя"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            rows = cursor.execute(
                "SELECT * FROM orders WHERE user_id = ? ORDER BY created_at DESC",
                (user_id,)
            ).fetchall()
            return [dict(row) for row in rows]
        finally:
            conn.close()
    
    def update_order_status(self, order_id: int, status: str) -> None:
        """Обновить статус заказа"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute(
                "UPDATE orders SET status = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                (status, order_id)
            )
            conn.commit()
        finally:
            conn.close()
    
    # ============ PAYMENTS ============
    
    def create_payment(self, order_id: int, amount: float, yookassa_id: Optional[str] = None) -> Dict[str, Any]:
        """Создать платёж"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute(
                """INSERT INTO payments (order_id, amount, status, yookassa_id)
                   VALUES (?, ?, 'pending', ?)""",
                (order_id, amount, yookassa_id)
            )
            conn.commit()
            
            payment_id = cursor.lastrowid
            payment = cursor.execute("SELECT * FROM payments WHERE id = ?", (payment_id,)).fetchone()
            return dict(payment)
        finally:
            conn.close()
    
    def update_payment_status(self, yookassa_id: str, status: str) -> None:
        """Обновить статус платежа"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute(
                "UPDATE payments SET status = ?, updated_at = CURRENT_TIMESTAMP WHERE yookassa_id = ?",
                (status, yookassa_id)
            )
            conn.commit()
        finally:
            conn.close()
    
    # ============ PARTNERS ============
    
    def create_partner(self, user_id: int, telegram_id: int, name: str,
                      commission_percent: float = 10) -> Dict[str, Any]:
        """Создать партнёра"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            referral_code = f"ref_{user_id}_{int(datetime.now().timestamp())}"
            
            cursor.execute(
                """INSERT INTO partners (user_id, telegram_id, name, commission_percent, referral_code)
                   VALUES (?, ?, ?, ?, ?)""",
                (user_id, telegram_id, name, commission_percent, referral_code)
            )
            conn.commit()
            
            partner = cursor.execute(
                "SELECT * FROM partners WHERE user_id = ?",
                (user_id,)
            ).fetchone()
            return dict(partner)
        finally:
            conn.close()
    
    def get_partner(self, partner_id: int) -> Optional[Dict[str, Any]]:
        """Получить партнёра"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            row = cursor.execute(
                "SELECT * FROM partners WHERE id = ?",
                (partner_id,)
            ).fetchone()
            return dict(row) if row else None
        finally:
            conn.close()
    
    def add_partner_earnings(self, partner_id: int, order_id: int, amount: float) -> None:
        """Добавить начисление партнёру"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute(
                """INSERT INTO partner_earnings (partner_id, order_id, amount, status)
                   VALUES (?, ?, ?, 'pending')""",
                (partner_id, order_id, amount)
            )
            
            # Обновить баланс партнёра
            cursor.execute(
                "UPDATE partners SET balance = balance + ? WHERE id = ?",
                (amount, partner_id)
            )
            
            conn.commit()
        finally:
            conn.close()
    
    # ============ ANALYTICS ============
    
    def get_analytics(self) -> Dict[str, Any]:
        """Получить аналитику"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            # Всего заказов
            total_orders = cursor.execute(
                "SELECT COUNT(*) as count FROM orders"
            ).fetchone()['count']
            
            # Оплаченных заказов
            paid_orders = cursor.execute(
                "SELECT COUNT(*) as count FROM orders WHERE status IN ('paid', 'completed')"
            ).fetchone()['count']
            
            # Общий доход
            total_revenue = cursor.execute(
                "SELECT SUM(final_price) as sum FROM orders WHERE status IN ('paid', 'completed')"
            ).fetchone()['sum'] or 0
            
            # Всего пользователей
            total_users = cursor.execute(
                "SELECT COUNT(*) as count FROM users"
            ).fetchone()['count']
            
            # Топ модулей (используя нормализованную таблицу)
            top_modules = cursor.execute(
                """SELECT m.name, COUNT(om.order_id) as times_ordered
                   FROM modules m
                   LEFT JOIN order_modules om ON m.id = om.module_id
                   LEFT JOIN orders o ON om.order_id = o.id
                   WHERE o.status IN ('paid', 'completed') OR o.id IS NULL
                   GROUP BY m.id
                   ORDER BY times_ordered DESC
                   LIMIT 5"""
            ).fetchall()
            
            return {
                "total_orders": total_orders,
                "paid_orders": paid_orders,
                "total_revenue": total_revenue,
                "total_users": total_users,
                "top_modules": [dict(m) for m in top_modules],
                "conversion_rate": round((paid_orders / total_orders * 100) if total_orders > 0 else 0, 2)
            }
        finally:
            conn.close()
    
    # ============ FAQ ============
    
    def get_faq(self, category: Optional[str] = None) -> List[Dict[str, Any]]:
        """Получить FAQ"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            query = "SELECT * FROM faq WHERE is_active = 1"
            params = []
            
            if category:
                query += " AND category = ?"
                params.append(category)
            
            query += " ORDER BY category, order_index"
            
            rows = cursor.execute(query, params).fetchall()
            return [dict(row) for row in rows]
        finally:
            conn.close()

    def log_action(self, user_id: int, action: str, data: Optional[Dict[str, Any]] = None) -> None:
        """Записать действие пользователя в таблицу logs"""
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            payload = json.dumps(data or {})
            cursor.execute(
                "INSERT INTO logs (user_id, action, data) VALUES (?, ?, ?)",
                (user_id, action, payload)
            )
            conn.commit()
        finally:
            conn.close()

    # Compatibility wrapper: alias used by backend/main.py
    async def add_user(self, user_id: int, username: Optional[str] = None, first_name: Optional[str] = None, last_name: Optional[str] = None) -> Dict[str, Any]:
        """Совместимый метод: добавляет или получает пользователя"""
        fname: str = first_name if first_name is not None else ''
        return self.get_or_create_user(int(user_id), str(fname), username)


