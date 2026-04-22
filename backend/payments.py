"""YooKassa payment integration module"""

import logging
from yookassa import Configuration, Payment
from config import settings
import uuid

logger = logging.getLogger(__name__)

# Configure YooKassa
Configuration.account_id = settings.YOOKASSA_SHOP_ID
Configuration.secret_key = settings.YOOKASSA_API_KEY


def create_yookassa_payment(amount: float, order_id: int, return_url: str) -> tuple:
    """
    Create payment in YooKassa
    
    Args:
        amount: Payment amount in rubles
        order_id: Order ID for metadata
        return_url: URL to return after payment
    
    Returns:
        Tuple of (payment_id, confirmation_url)
    """
    try:
        payment = Payment.create(
            {
                "amount": {
                    "value": str(amount),
                    "currency": "RUB"
                },
                "confirmation": {
                    "type": "redirect",
                    "return_url": return_url
                },
                "metadata": {
                    "order_id": order_id
                },
                "description": f"ModularBotBuilder Order #{order_id}"
            },
            uuid.uuid4()
        )
        
        logger.info(f"✅ Payment created in YooKassa: {payment.id}")
        return payment.id, payment.confirmation.confirmation_url
    except Exception as e:
        logger.error(f"❌ YooKassa payment creation error: {e}")
        raise


def get_payment_status(payment_id: str) -> str:
    """Get payment status from YooKassa"""
    try:
        payment = Payment.find_one(payment_id)
        logger.info(f"Payment {payment_id} status: {payment.status}")
        return payment.status
    except Exception as e:
        logger.error(f"❌ Error getting payment status: {e}")
        return None


def verify_webhook_signature(request_body: bytes, signature: str) -> bool:
    """Verify webhook signature from YooKassa"""
    import hashlib
    import base64
    
    try:
        # Calculate expected signature
        data = request_body + settings.YOOKASSA_API_KEY.encode()
        expected_signature = base64.b64encode(
            hashlib.sha256(data).digest()
        ).decode()
        
        return signature == expected_signature
    except Exception as e:
        logger.error(f"❌ Signature verification error: {e}")
        return False
