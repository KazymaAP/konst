# Type stubs для модулей
from typing import Any, Optional, Dict

# Типы для инициализации модулей
class DatabaseManager:
    def __init__(self) -> None: ...
    def get_or_create_user(self, telegram_id: int, first_name: str, username: Optional[str]) -> Dict[str, Any]: ...
    def log_action(self, user_id: int, action: str) -> None: ...

class Config:
    LOG_LEVEL: str
    BUSINESS_NAME: Optional[str]
    BOT_TOKEN: str

# Для всех модулей
db: Optional[DatabaseManager]
config: Optional[Config]
bot: Any
