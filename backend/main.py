"""
FastAPI Backend для ModularBotBuilder - ПОЛНАЯ РЕАЛИЗАЦИЯ
Управление заказами, платежами, пользователями, аналитикой
Версия 2.0 - полнофункциональный API
"""

from fastapi import FastAPI, HTTPException, Depends, Request, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import logging
import json
import os
from datetime import datetime
from typing import List, Optional, Dict
from pathlib import Path

from config import settings
from database import Database
from auth import create_token, verify_token, verify_telegram_init_data
from tasks import build_bot_task
from payments import create_yookassa_payment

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

@app.on_event("startup")
async def startup_event() -> None:
    """Инициализация при старте"""
    try:
        # Создать БД если нет
        schema_path = Path(__file__).parent / "schema.sql"
        if schema_path.exists():
            with open(schema_path, 'r', encoding='utf-8') as f:
                conn = db.get_connection()
                conn.executescript(f.read())
                conn.close()
        
        logger.info("✅ Backend успешно инициализирован")
    except Exception as e:
        logger.error(f"❌ Ошибка инициализации: {e}")

# ============ ХЕЛПЕРЫ ============

def get_user_from_header(request: Request) -> Dict:
    """Получить user_id из Authorization header"""
    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Unauthorized")
    
    try:
        token = auth.split(" ")[1]
        payload = verify_token(token)
        user_id = payload.get('user_id')
        if not user_id:
            raise HTTPException(status_code=401, detail="Invalid token")
        user = db.get_or_create_user(payload.get('telegram_id'), "User")
        return user
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Token verification error: {e}")
        raise HTTPException(status_code=401, detail="Invalid token")

# ============ ПУБЛИЧНЫЕ ЭНДПОИНТЫ ============

@app.get("/")
async def root() -> None:
    """Проверка здоровья API"""
    return {
        "status": "online",
        "service": "ModularBotBuilder API",
        "version": "2.0.0"
    }

@app.post("/api/auth")
async def authenticate(request: Request) -> None:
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
        
        if not telegram_id or not first_name:
            raise HTTPException(status_code=400, detail="Missing fields")
        
        user = db.get_or_create_user(telegram_id, first_name, username)
        token = create_token(user['id'], telegram_id)
        
        return {
            "status": "success",
            "user_id": user['id'],
            "telegram_id": user['telegram_id'],
            "token": token
        }
    except Exception as e:
        logger.error(f"❌ Auth error: {e}")
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/catalog")
async def get_catalog(
    category: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    request: Request = None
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
async def create_order(req: CreateOrderRequest, request: Request) -> None:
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
        order = db.create_order(
            user_id=user['id'],
            business_name=req.business_name,
            contact_telegram=req.contact_telegram,
            bot_token=req.bot_token,
            module_ids=req.module_ids,
            total_price=total_price,
            discount_percent=discount,
            wishes=req.wishes
        )
        
        # Создать платёж
        payment = db.create_payment(order['id'], order['final_price'])
        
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
async def get_user_orders(request: Request) -> None:
    """Получить заказы текущего пользователя"""
    try:
        user = get_user_from_header(request)
        orders = db.get_user_orders(user['id'])
        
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
async def payment_webhook(request: Request) -> None:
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

@app.get("/api/partner/info")
async def get_partner_info(request: Request) -> None:
    """Получить информацию о партнёре"""
    try:
        user = get_user_from_header(request)
        
        conn = db.get_connection()
        partner = conn.execute(
            "SELECT * FROM partners WHERE user_id = ?",
            (user['id'],)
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

# ============ АДМИН ЭНДПОИНТЫ ============

def check_admin(request: Request) -> Dict:
    """Проверить что это админ"""
    user = get_user_from_header(request)
    conn = db.get_connection()
    user_data = conn.execute(
        "SELECT is_admin FROM users WHERE id = ?",
        (user['id'],)
    ).fetchone()
    conn.close()
    
    if not user_data or not user_data['is_admin']:
        raise HTTPException(status_code=403, detail="Admin only")
    
    return user

@app.get("/api/admin/orders")
async def admin_get_orders(request: Request) -> None:
    """Получить все заказы (только админ)"""
    try:
        admin = check_admin(request)
        
        conn = db.get_connection()
        orders = conn.execute(
            "SELECT * FROM orders ORDER BY created_at DESC"
        ).fetchall()
        conn.close()
        
        formatted = []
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
async def admin_update_order_status(order_id: int, req: UpdateOrderStatusRequest, request: Request) -> None:
    """Обновить статус заказа (только админ)"""
    try:
        admin = check_admin(request)
        db.update_order_status(order_id, req.status)
        
        return {"status": "success", "message": f"Order {order_id} updated to {req.status}"}
    except Exception as e:
        logger.error(f"❌ Update order error: {e}")
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/admin/analytics")
async def admin_get_analytics(request: Request) -> None:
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
    max_uses: int = None,
    expires_at: str = None,
    request: Request = None
) -> None:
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
async def list_promocodes(request: Request) -> None:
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
async def delete_promocode(code: str, request: Request) -> None:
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
