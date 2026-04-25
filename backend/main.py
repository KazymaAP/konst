"""
FastAPI Backend для ModularBotBuilder - ПОЛНАЯ РЕАЛИЗАЦИЯ
Управление заказами, платежами, пользователями, аналитикой
Версия 2.0 - полнофункциональный API
"""

import os
from pathlib import Path
from fastapi import FastAPI, HTTPException, Request, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import logging
from typing import List, Optional, Dict, Any

# Загрузить переменные окружения
from dotenv import load_dotenv
load_dotenv(Path(__file__).parent / ".env")

from config import settings
from database import Database
from auth import create_token, verify_token

# ============ ИНИЦИАЛИЗАЦИЯ ============

logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Инициализировать БД
DB_PATH = settings.DATABASE_URL.replace("sqlite:///", "")
db = Database(DB_PATH)

app = FastAPI(
    title="ModularBotBuilder API v2.0",
    description="Полнофункциональный API конструктора Telegram-ботов",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============ PYDANTIC MODELS ============

class AuthRequest(BaseModel):
    telegram_id: int
    first_name: str
    username: Optional[str] = None

class CreateOrderRequest(BaseModel):
    business_name: str
    contact_telegram: str
    bot_token: str
    module_ids: List[int]
    promocode: Optional[str] = None
    wishes: Optional[str] = None

class UpdateOrderStatusRequest(BaseModel):
    status: str  # pending, paid, building, completed, failed

class PartnerWithdrawRequest(BaseModel):
    amount: float
    payment_method: str

# ============ STARTUP ============

@app.on_event("startup")  # type: ignore
async def startup_event() -> None:
    """Инициализация при старте"""
    try:
        # Создать БД если нет
        schema_path = Path(__file__).parent / "schema.sql"
        if schema_path.exists():
            conn = db.get_connection()
            try:
                with open(schema_path, 'r', encoding='utf-8') as f:
                    conn.executescript(f.read())
                conn.commit()
            finally:
                conn.close()
        
        # Загрузить тестовые модули если таблица пуста
        modules_count = len(db.get_all_modules())
        if modules_count == 0:
            logger.info("📦 Загрузка тестовых модулей...")
            from seed_modules import MODULES_DATA
            db.seed_modules(MODULES_DATA)
        
        # Загрузить FAQ если таблица пуста
        conn = db.get_connection()
        faq_count = conn.execute("SELECT COUNT(*) as count FROM faq").fetchone()['count']
        conn.close()
        
        if faq_count == 0:
            logger.info("❓ Загрузка FAQ...")
            faq_data = [
                ("Общие вопросы", "Как выбрать нужные модули?", 
                 "Выберите модули из каталога в зависимости от функций, которые вам нужны", 1),
                ("Общие вопросы", "Что входит в заказ?",
                 "В заказ входят выбранные вами модули, интегрированные в один бот", 2),
                ("Оплата", "Какие способы оплаты доступны?",
                 "Мы принимаем платежи через ЮКассу: карты, электронные кошельки, Яндекс.Касса", 1),
                ("Оплата", "Есть ли возврат средств?",
                 "Да, возврат возможен в течение 7 дней после покупки, если бот не был собран", 2),
                ("Техническая поддержка", "Как получить помощь?",
                 "Напишите в чат поддержки или на email: support@example.com", 1),
                ("Техническая поддержка", "Как обновить модули?",
                 "Свяжитесь с поддержкой - мы обновим ваш бот бесплатно", 2),
            ]
            
            conn = db.get_connection()
            cursor = conn.cursor()
            for category, question, answer, order_idx in faq_data:
                cursor.execute(
                    "INSERT INTO faq (category, question, answer, order_index, is_active) VALUES (?, ?, ?, ?, 1)",
                    (category, question, answer, order_idx)
                )
            conn.commit()
            conn.close()
            logger.info("✅ FAQ загружена")
        
        logger.info("✅ Backend успешно инициализирован")
    except Exception as e:
        logger.error(f"❌ Ошибка инициализации: {e}")

# ============ ХЕЛПЕРЫ ============

def get_user_from_header(request: Request) -> Dict[str, Any]:
    """Получить user_id из Authorization header"""
    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Unauthorized")
    
    try:
        token = auth.split(" ")[1]
        payload = verify_token(token)
        if not payload:
            raise HTTPException(status_code=401, detail="Invalid token")
        user_id = payload.get('user_id')
        if not user_id:
            raise HTTPException(status_code=401, detail="Invalid token")
        telegram_id = payload.get('telegram_id')
        first_name = payload.get('first_name', '')
        username = payload.get('username')
        if telegram_id is None:
            raise HTTPException(status_code=401, detail="Invalid token: missing telegram_id")
        try:
            telegram_id = int(telegram_id)  # type: ignore
        except Exception:
            raise HTTPException(status_code=401, detail="Invalid telegram_id in token")
        user = db.get_or_create_user(telegram_id, str(first_name), username)
        # Normalize keys for compatibility
        result: Dict[str, Any] = dict(user)
        if 'user_id' in result:
            result['id'] = result['user_id']
        elif 'id' in result:
            result['user_id'] = result['id']
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Token verification error: {e}")
        raise HTTPException(status_code=401, detail="Invalid token")

# ============ ПУБЛИЧНЫЕ ЭНДПОИНТЫ ============

@app.get("/")
async def root() -> Dict[str, str]:
    """Проверка здоровья API"""
    return {
        "status": "online",
        "service": "ModularBotBuilder API",
        "version": "2.0.0"
    }

@app.get("/health")
async def health_check() -> Dict[str, str]:
    """Общее здоровье сервиса (легковесная проверка базы данных)"""
    try:
        # Простейшая проверка БД через синхронное соединение
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT 1")
        conn.close()
        return {"status": "ok", "db": "ok"}
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(status_code=503, detail="unhealthy")

@app.post("/api/auth")
async def authenticate(request: Request) -> Dict[str, Any]:
    """Аутентификация пользователя"""
    try:
        data = await request.json()
    except ValueError as e:
        # JSON невалиден
        raise HTTPException(status_code=400, detail="Invalid JSON format")
    
    try:
        telegram_id = data.get("telegram_id")
        first_name = data.get("first_name")
        username = data.get("username")

        if telegram_id is None:
            raise HTTPException(status_code=400, detail="Missing telegram_id")
        try:
            telegram_id = int(telegram_id)
        except Exception:
            raise HTTPException(status_code=400, detail="Invalid telegram_id")
        if not first_name:
            raise HTTPException(status_code=400, detail="Missing first_name")
        user = db.get_or_create_user(telegram_id, first_name, username)
        uid = user.get('user_id') or user.get('id')
        try:
            user_id = int(uid)
        except Exception:
            user_id = 0
        token = create_token(user_id, telegram_id)
        return {
            "status": "success",
            "user_id": user_id,
            "telegram_id": user.get('telegram_id'),
            "first_name": user.get('first_name'),
            "username": user.get('username'),
            "created_at": user.get('created_at'),
            "is_admin": bool(user.get('is_admin', 0)),
            "token": token
        }
    except Exception as e:
        logger.error(f"❌ Auth error: {e}")
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/catalog")
async def get_catalog(
    request: Request, category: Optional[str] = Query(None),
    search: Optional[str] = Query(None)
):
    """Получить каталог модулей с фильтрами"""
    try:
        modules = db.get_all_modules(category=category, search=search)
        
        # Форматировать ответ
        formatted = []
        for mod in modules:
            formatted.append({
                "id": mod['id'],
                "name": mod['name'],
                "category": mod['category'],
                "description": mod['description'],
                "price": mod['price'],
                "active": bool(mod['active'])
            })
        
        return {
            "status": "success",
            "total": len(formatted),
            "modules": formatted
        }
    except Exception as e:
        logger.error(f"❌ Catalog error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/order")
async def create_order(req: CreateOrderRequest, request: Request) -> Dict[str, Any]:
    """Создать новый заказ"""
    try:
        user = get_user_from_header(request)
        
        # Валидировать формат токена бота
        # Правильный формат: 123456789:ABCdef...XYZ
        parts = req.bot_token.split(':')
        if len(parts) != 2 or not parts[0].isdigit() or len(parts[1]) < 20:
            raise HTTPException(
                status_code=400, 
                detail="Invalid bot token format. Expected: BOT_ID:TOKEN_STRING"
            )
        
        # Посчитать цену
        modules = [db.get_module(m_id) for m_id in req.module_ids]
        modules = [m for m in modules if m]  # отфильтровать None
        
        if not modules:
            raise HTTPException(status_code=400, detail="No modules found")
        
        total_price = sum(m['price'] for m in modules)
        discount = 0
        
        # Применить скидку (3+ модуля = 10%, 5+ = 20%)
        if len(modules) >= 5:
            discount = 20
        elif len(modules) >= 3:
            discount = 10
        
        # Применить промокод если есть
        if req.promocode:
            conn = db.get_connection()
            promo = conn.execute(
                "SELECT * FROM promocodes WHERE code = ? AND active = 1",
                (req.promocode,)
            ).fetchone()
            conn.close()
            
            if promo:
                discount = promo['discount_percent']
            else:
                raise HTTPException(status_code=400, detail="Invalid promocode")
        
        # Создать заказ
        user_id_raw = user.get('user_id') or user.get('id')
        try:
            user_id_for_order = int(user_id_raw)
        except Exception:
            user_id_for_order = user_id_raw
        
        logger.info(f"📝 Создание заказа для пользователя {user_id_for_order}: {len(modules)} модулей")
        
        order = db.create_order(
            user_id=user_id_for_order,
            business_name=req.business_name,
            contact_telegram=req.contact_telegram,
            bot_token=req.bot_token,
            module_ids=req.module_ids,
            total_price=total_price,
            discount_percent=discount,
            wishes=req.wishes
        )
        
        logger.info(f"✅ Заказ #{order['id']} создан успешно")
        
        # Создать платёж
        payment = db.create_payment(order['id'], order['final_price'])
        
        logger.info(f"💳 Платёж #{payment['id']} для заказа #{order['id']} создан")
        
        return {
            "status": "success",
            "order_id": order['id'],
            "payment_id": payment['id'],
            "total": order['total_price'],
            "discount": discount,
            "final_price": order['final_price']
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Order error: {e}")
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/orders/my")
async def get_user_orders(request: Request) -> Dict[str, Any]:
    """Получить заказы текущего пользователя"""
    try:
        user = get_user_from_header(request)
        user_id_for_orders = user.get('user_id') or user.get('id')
        # Normalize to int if possible
        if isinstance(user_id_for_orders, str) and user_id_for_orders.isdigit():
            user_id_for_orders = int(user_id_for_orders)
        orders = db.get_user_orders(user_id_for_orders)
        
        formatted = []
        for order in orders:
            formatted.append({
                "id": order['id'],
                "status": order['status'],
                "business_name": order['business_name'],
                "final_price": order['final_price'],
                "created_at": order['created_at'],
                "zip_file_url": order['zip_file_url']
            })
        
        return {
            "status": "success",
            "orders": formatted
        }
    except Exception as e:
        logger.error(f"❌ Get orders error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/payment/webhook")
async def payment_webhook(request: Request) -> Dict[str, str]:
    """Webhook от ЮKassa для успешных платежей"""
    try:
        # Безопасная обработка JSON
        try:
            data = await request.json()
        except ValueError as e:
            logger.warning(f"Invalid JSON in webhook: {e}")
            return {"status": "error", "detail": "Invalid JSON"}
        
        # Проверить тип события
        if data.get("type") != "notification":
            return {"status": "ok"}
        
        payment_data = data.get("object", {})
        if payment_data.get("status") != "succeeded":
            return {"status": "ok"}
        
        yookassa_id = payment_data.get("id")
        
        # Найти платёж и заказ
        conn = db.get_connection()
        cursor = conn.cursor()
        
        try:
            payment = cursor.execute(
                "SELECT * FROM payments WHERE yookassa_id = ?",
                (yookassa_id,)
            ).fetchone()
            
            if payment:
                order_id = payment['order_id']
                
                # Обновить статусы
                db.update_payment_status(yookassa_id, "succeeded")
                db.update_order_status(order_id, "paid")
                
                logger.info(f"✅ Платёж {yookassa_id} успешен, заказ {order_id}")
                
                # TODO: На Vercel использовать очередь (RabbitMQ, Celery, AWS SQS)
                # Для локальной разработки запустить builder отдельно:
                # cd builder && python builder.py {order_id}
                logger.info(f"📦 Заказ оплачен. Для сборки бота запустите: python builder/builder.py {order_id}")
        finally:
            conn.close()
        
        return {"status": "ok"}
    except Exception as e:
        logger.error(f"❌ Webhook error: {e}")
        return {"status": "ok"}

@app.get("/api/faq")
async def get_faq(request: Request, category: Optional[str] = Query(None)) -> Dict[str, Any]:
    """Получить FAQ с возможностью фильтрации по категории"""
    try:
        faqs = db.get_faq(category=category)
        
        formatted = []
        for faq in faqs:
            formatted.append({
                "id": faq['id'],
                "category": faq['category'],
                "question": faq['question'],
                "answer": faq['answer'],
                "order_index": faq['order_index']
            })
        
        # Получить список категорий
        all_faqs = db.get_faq()
        categories = list(set(f['category'] for f in all_faqs))
        
        return {
            "status": "success",
            "faq_items": formatted,
            "categories": sorted(categories)
        }
    except Exception as e:
        logger.error(f"❌ FAQ error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


async def get_partner_info(request: Request) -> Dict[str, Any]:
    """Получить информацию о партнёре"""
    try:
        user = get_user_from_header(request)
        
        conn = db.get_connection()
        partner = conn.execute(
            "SELECT * FROM partners WHERE user_id = ?",
            (user.get('user_id') or user.get('id'),)
        ).fetchone()
        conn.close()
        
        if not partner:
            raise HTTPException(status_code=404, detail="Not a partner")
        
        return {
            "status": "success",
            "partner": {
                "id": partner['id'],
                "balance": partner['balance'],
                "commission": partner['commission_percent'],
                "referral_code": partner['referral_code'],
                "referral_link": f"{settings.FRONTEND_URL}?ref={partner['referral_code']}"
            }
        }
    except Exception as e:
        logger.error(f"❌ Partner info error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/partner/withdraw")
async def partner_withdraw(req: PartnerWithdrawRequest, request: Request) -> Dict[str, Any]:
    """Запросить вывод средств партнёром"""
    try:
        user = get_user_from_header(request)
        
        conn = db.get_connection()
        partner = conn.execute(
            "SELECT * FROM partners WHERE user_id = ?",
            (user.get('user_id') or user.get('id'),)
        ).fetchone()
        
        if not partner:
            conn.close()
            raise HTTPException(status_code=404, detail="Not a partner")
        
        if partner['balance'] < req.amount:
            conn.close()
            raise HTTPException(status_code=400, detail="Insufficient balance")
        
        # Создать запрос на вывод
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO partner_withdrawals (partner_id, amount, payment_method, status)
               VALUES (?, ?, ?, 'pending')""",
            (partner['id'], req.amount, req.payment_method)
        )
        
        # Уменьшить баланс
        cursor.execute(
            "UPDATE partners SET balance = balance - ? WHERE id = ?",
            (req.amount, partner['id'])
        )
        
        conn.commit()
        withdrawal_id = cursor.lastrowid
        conn.close()
        
        logger.info(f"✅ Запрос вывода #{withdrawal_id} от партнера {partner['id']}")
        
        return {
            "status": "success",
            "withdrawal_id": withdrawal_id,
            "amount": req.amount,
            "message": "Запрос на вывод средств создан. Ожидайте обработки."
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Withdraw error: {e}")
        raise HTTPException(status_code=400, detail=str(e))



def check_admin(request: Request) -> Dict[str, Any]:
    """Проверить что это админ"""
    user = get_user_from_header(request)
    conn = db.get_connection()
    uid = user.get('user_id') or user.get('id')
    user_data = conn.execute(
        "SELECT is_admin FROM users WHERE user_id = ?",
        (uid,)
    ).fetchone()
    conn.close()
    
    if not user_data or not user_data['is_admin']:
        raise HTTPException(status_code=403, detail="Admin only")
    
    return user
@app.get("/api/admin/orders")
async def admin_get_orders(request: Request) -> Dict[str, Any]:
    """Получить все заказы (только админ)"""
    try:
        admin = check_admin(request)
        
        conn = db.get_connection()
        orders: List[Any] = conn.execute(
            "SELECT * FROM orders ORDER BY created_at DESC"
        ).fetchall()
        conn.close()
        
        formatted: List[Dict[str, Any]] = []
        for order in orders:
            formatted.append({
                "id": order['id'],
                "user_id": order['user_id'],
                "status": order['status'],
                "final_price": order['final_price'],
                "created_at": order['created_at']
            })
        
        return {
            "status": "success",
            "orders": formatted
        }
    except Exception as e:
        logger.error(f"❌ Admin orders error: {e}")
        raise HTTPException(status_code=403, detail="Access denied")

@app.post("/api/admin/order/{order_id}/status")
async def admin_update_order_status(order_id: int, req: UpdateOrderStatusRequest, request: Request) -> Dict[str, str]:
    """Обновить статус заказа (только админ)"""
    try:
        admin = check_admin(request)
        db.update_order_status(order_id, req.status)
        
        return {"status": "success", "message": f"Order {order_id} updated to {req.status}"}
    except Exception as e:
        logger.error(f"❌ Update order error: {e}")
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/admin/analytics")
async def admin_get_analytics(request: Request) -> Dict[str, Any]:
    """Получить аналитику (только админ)"""
    try:
        admin = check_admin(request)
        analytics = db.get_analytics()
        
        return {
            "status": "success",
            "analytics": analytics
        }
    except Exception as e:
        logger.error(f"❌ Analytics error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/admin/promocodes")
async def create_promocode(
    code: str,
    discount_percent: float,
    request: Request,
    max_uses: Optional[int] = None,
    expires_at: Optional[str] = None
) -> Dict[str, str]:
    """Создать промокод (только админ)"""
    try:
        if request:
            admin = check_admin(request)
        
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            """INSERT INTO promocodes (code, discount_percent, max_uses, is_active, expires_at)
               VALUES (?, ?, ?, 1, ?)""",
            (code.upper(), discount_percent, max_uses, expires_at)
        )
        conn.commit()
        conn.close()
        
        logger.info(f"✅ Промокод {code} создан")
        return {"status": "success", "code": code}
    except Exception as e:
        logger.error(f"❌ Promo creation error: {e}")
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/admin/promocodes")
async def list_promocodes(request: Request) -> Dict[str, Any]:
    """Получить все промокоды (только админ)"""
    try:
        admin = check_admin(request)
        conn = db.get_connection()
        cursor = conn.cursor()
        
        rows = cursor.execute("SELECT * FROM promocodes ORDER BY created_at DESC").fetchall()
        conn.close()
        
        return {
            "status": "success",
            "promocodes": [dict(row) for row in rows]
        }
    except Exception as e:
        logger.error(f"❌ List promocodes error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/admin/promocodes/{code}")
async def delete_promocode(code: str, request: Request) -> Dict[str, str]:
    """Удалить промокод (только админ)"""
    try:
        admin = check_admin(request)
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM promocodes WHERE code = ?", (code.upper(),))
        conn.commit()
        conn.close()
        
        logger.info(f"✅ Промокод {code} удален")
        return {"status": "success"}
    except Exception as e:
        logger.error(f"❌ Delete promocode error: {e}")
        raise HTTPException(status_code=400, detail=str(e))

# ============ POINT OF ENTRY ============

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )
