"""Celery tasks for async operations"""

import logging
from celery import Celery
import os
from pathlib import Path

logger = logging.getLogger(__name__)

# Configure Celery
celery_app = Celery(
    'modular_bot_builder',
    broker=os.getenv('CELERY_BROKER_URL', 'redis://localhost:6379/0'),
    backend=os.getenv('CELERY_RESULT_BACKEND', 'redis://localhost:6379/1')
)

celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
)


@celery_app.task(bind=True, max_retries=3)
def build_bot_task(self, order_id: int, bot_token: str, enabled_modules: list, business_name: str):
    """Build bot asynchronously"""
    try:
        from database import Database
        from builder.builder import BotBuilder
        
        logger.info(f"🔨 Starting bot build for order {order_id}")
        
        db = Database(os.getenv('DATABASE_URL', 'sqlite:///./data.db').replace('sqlite:///', ''))
        
        # Update order status to 'building'
        db.update_order_status(order_id, 'building')
        
        # Build bot
        builder = BotBuilder(order_id=order_id)
        success = builder.build(
            bot_token=bot_token,
            enabled_modules=enabled_modules,
            business_name=business_name
        )
        
        if success:
            download_url = builder.get_download_url(base_url=os.getenv('FRONTEND_URL', 'https://yourdomain.com'))
            db.update_order_status(order_id, 'completed')
            logger.info(f"✅ Bot built successfully: {order_id}")
            return {
                'status': 'success',
                'order_id': order_id,
                'download_url': download_url
            }
        else:
            db.update_order_status(order_id, 'failed')
            logger.error(f"❌ Build failed for order {order_id}")
            return {'status': 'failed', 'order_id': order_id}
    
    except Exception as exc:
        logger.error(f"❌ Build task error: {exc}")
        # Retry task
        raise self.retry(exc=exc, countdown=60)


@celery_app.task
def send_notification(user_id: int, message: str):
    """Send notification to user"""
    try:
        logger.info(f"📢 Sending notification to user {user_id}")
        # Implementation for sending notification (e.g., Telegram)
    except Exception as e:
        logger.error(f"❌ Notification error: {e}")


@celery_app.task
def cleanup_old_orders():
    """Clean up old incomplete orders"""
    try:
        from database import Database
        from datetime import datetime, timedelta
        
        db = Database(os.getenv('DATABASE_URL', 'sqlite:///./data.db').replace('sqlite:///', ''))
        conn = db.get_connection()
        
        # Delete orders older than 30 days with status 'pending'
        cutoff_date = (datetime.now() - timedelta(days=30)).isoformat()
        conn.execute(
            "DELETE FROM orders WHERE status = 'pending' AND created_at < ?",
            (cutoff_date,)
        )
        conn.commit()
        conn.close()
        
        logger.info("✅ Cleanup completed")
    except Exception as e:
        logger.error(f"❌ Cleanup error: {e}")
