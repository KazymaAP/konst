#!/usr/bin/env python3
"""
Builder.py - Скрипт автоматической сборки кастомных Telegram-ботов
Копирует шаблон, удаляет неактивные модули, заменяет токен и упаковывает в ZIP
"""

import os
import shutil
import zipfile
from pathlib import Path
from typing import List, Dict, Any
import logging

# ============ ЛОГИРОВАНИЕ ============

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ============ КОНФИГУРАЦИЯ ============

# Используем абсолютные пути от расположения этого файла
SCRIPT_DIR = Path(__file__).parent
PROJECT_ROOT = SCRIPT_DIR.parent
TEMPLATE_DIR = PROJECT_ROOT / "bot_template"
ORDERS_DIR = SCRIPT_DIR / "orders"
OUTPUT_DIR = ORDERS_DIR

class BotBuilder:
    """Класс для сборки кастомных ботов"""
    
    def __init__(self, order_id: int):
        """
        Инициализирует builder
        
        Args:
            order_id: ID заказа
        """
        self.order_id = order_id
        self.order_dir = OUTPUT_DIR / f"order_{order_id}"
        self.output_zip = OUTPUT_DIR / f"order_{order_id}.zip"
    
    def validate_bot_token(self, token: str) -> bool:
        """
        Валидирует токен Telegram бота
        
        Args:
            token: Токен от @BotFather
        
        Returns:
            True если токен валидный
        """
        # Простая проверка формата: должен быть вида "123:ABC"
        parts = token.split(":")
        if len(parts) != 2:
            logger.error(f"Invalid token format: {token}")
            return False
        
        if not parts[0].isdigit() or len(parts[1]) < 20:
            logger.error(f"Invalid token format: {token}")
            return False
        
        return True
    
    def copy_template(self) -> bool:
        """Копирует шаблон бота в папку заказа"""
        try:
            # Удаляем старую папку если существует
            if self.order_dir.exists():
                shutil.rmtree(self.order_dir)
            
            # Копируем шаблон
            shutil.copytree(TEMPLATE_DIR, self.order_dir)
            logger.info(f"Template copied to {self.order_dir}")
            return True
        except Exception as e:
            logger.error(f"Error copying template: {e}")
            return False
    
    def remove_disabled_modules(self, enabled_modules: List[str]) -> bool:
        """
        Удаляет отключённые модули по точному совпадению имён файлов
        
        Args:
            enabled_modules: Список имён файлов активных модулей (без расширения)
        
        Returns:
            True если успешно
        """
        try:
            modules_dir = self.order_dir / "modules"
            
            if not modules_dir.exists():
                logger.error(f"Modules directory not found: {modules_dir}")
                return False
            
            # Нормализуем названия модулей (приводим в нижний регистр)
            enabled_set = {m.lower().replace('.py', '') for m in enabled_modules}
            
            removed_count = 0
            kept_count = 0
            for module_file in modules_dir.glob("*.py"):
                # Пропускаем __init__.py и 00_template.py
                if module_file.name in ["__init__.py", "00_template.py"]:
                    continue
                
                # Проверяем по точному совпадению имён файлов
                module_name = module_file.stem.lower()
                
                if module_name in enabled_set:
                    kept_count += 1
                else:
                    # Удаляем файл
                    module_file.unlink()
                    logger.info(f"Removed disabled module: {module_file.name}")
                    removed_count += 1
            
            logger.info(f"Module removal complete: kept={kept_count}, removed={removed_count}, enabled_count={len(enabled_set)}")
            return True
        except Exception as e:
            logger.error(f"Error removing modules: {e}")
            return False
    
    def update_config(self, config_data: Dict[str, Any]) -> bool:
        """
        Обновляет конфигурацию бота
        
        Args:
            config_data: Словарь с данными конфигурации
        
        Returns:
            True если успешно
        """
        try:
            config_file = self.order_dir / "config.py"
            
            if not config_file.exists():
                logger.error(f"Config file not found: {config_file}")
                return False
            
            # Читаем текущий конфиг
            with open(config_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Обновляем BUSINESS_NAME если указано
            if 'business_name' in config_data:
                content = content.replace(
                    'BUSINESS_NAME: str = "My Service"',
                    f'BUSINESS_NAME: str = "{config_data["business_name"]}"'
                )
            
            # Сохраняем
            with open(config_file, 'w', encoding='utf-8') as f:
                f.write(content)
            
            logger.info(f"Config updated")
            return True
        except Exception as e:
            logger.error(f"Error updating config: {e}")
            return False
    
    def update_env_file(self, bot_token: str, business_name: str) -> bool:
        """
        Обновляет .env файл
        
        Args:
            bot_token: Токен бота
            business_name: Название бизнеса
        
        Returns:
            True если успешно
        """
        try:
            env_file = self.order_dir / ".env"
            
            # Создаём содержимое .env
            env_content = f"""# Telegram Bot Token
BOT_TOKEN={bot_token}

# Название бизнеса
BUSINESS_NAME={business_name}

# Администраторы
ADMIN_IDS=123456789

# Database
DATABASE_PATH=data/bot.db

# Logging level
LOG_LEVEL=INFO

# Timezone
TIMEZONE=Europe/Moscow

# API polling timeout
POLLING_TIMEOUT=30
"""
            
            # Удаляем старый файл если есть
            if env_file.exists():
                env_file.unlink()
            
            # Создаём новый файл
            with open(env_file, 'w', encoding='utf-8') as f:
                f.write(env_content)
            
            logger.info(f".env file created")
            return True
        except Exception as e:
            logger.error(f"Error creating .env: {e}")
            return False
    
    def create_zip_archive(self) -> bool:
        """
        Упаковывает бота в ZIP архив
        
        Returns:
            True если успешно
        """
        try:
            # Удаляем старый архив если есть
            if self.output_zip.exists():
                self.output_zip.unlink()
            
            # Создаём архив
            with zipfile.ZipFile(self.output_zip, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for root, dirs, files in os.walk(self.order_dir):
                    for file in files:
                        file_path = Path(root) / file
                        arcname = file_path.relative_to(self.order_dir.parent)
                        
                        # Проверка безопасности пути (защита от path traversal)
                        if '..' in str(arcname) or str(arcname).startswith('/'):
                            logger.warning(f"Skipping potentially dangerous path: {arcname}")
                            continue
                        
                        zipf.write(file_path, arcname)
            
            # Получаем размер архива
            size_mb = self.output_zip.stat().st_size / (1024 * 1024)
            logger.info(f"ZIP archive created: {self.output_zip} ({size_mb:.2f} MB)")
            return True
        except Exception as e:
            logger.error(f"Error creating ZIP: {e}")
            return False
    
    def build(
        self,
        bot_token: str,
        enabled_modules: List[str],
        business_name: str = "My Bot",
        config_data: Dict[str, Any] = None
    ) -> bool:
        """
        Выполняет полную сборку бота
        
        Args:
            bot_token: Токен от @BotFather
            enabled_modules: Список активных модулей
            business_name: Название бизнеса
            config_data: Дополнительные параметры конфигурации
        
        Returns:
            True если успешно
        """
        logger.info(f"\n{'='*80}")
        logger.info(f"Building bot for order {self.order_id}")
        logger.info(f"{'='*80}")
        
        # Валидируем токен
        if not self.validate_bot_token(bot_token):
            logger.error(f"Invalid bot token format")
            return False
        
        # Копируем шаблон
        if not self.copy_template():
            return False
        
        # Удаляем неактивные модули
        if not self.remove_disabled_modules(enabled_modules):
            return False
        
        # Обновляем конфигурацию
        if config_data:
            if not self.update_config(config_data):
                return False
        
        # Обновляем .env файл
        if not self.update_env_file(bot_token, business_name):
            return False
        
        # Упаковываем в ZIP
        if not self.create_zip_archive():
            return False
        
        logger.info(f"\n✅ Bot built successfully!")
        logger.info(f"Archive: {self.output_zip}")
        logger.info(f"{'='*80}\n")
        return True
    
    def get_download_url(self, base_url: str = "https://yourshop.com") -> str:
        """
        Получает URL для скачивания
        
        Args:
            base_url: Базовый URL сервера
        
        Returns:
            Полный URL для скачивания
        """
        return f"{base_url}/downloads/order_{self.order_id}.zip"


# ============ ПРИМЕР ИСПОЛЬЗОВАНИЯ ============

if __name__ == "__main__":
    import sys
    
    # Проверяем аргументы
    if len(sys.argv) < 2:
        # Пример вызова если нет аргументов
        print("Modular Bot Builder - Builder Script v1.0")
        print("Usage: python builder.py <order_id> [--test]")
        print()
        print("Пример: python builder.py 123")
        print("Или для тестирования: python builder.py 1 --test")
        print()
        
        # Режим тестирования
        if "--test" in sys.argv or len(sys.argv) < 2:
            print("🔧 Тестовый режим...")
            order_id = 1
        else:
            sys.exit(1)
    else:
        try:
            order_id = int(sys.argv[1])
        except ValueError:
            print(f"❌ Ошибка: order_id должен быть числом, получено '{sys.argv[1]}'")
            sys.exit(1)
    
    # Создаём папку для заказов если её нет
    ORDERS_DIR.mkdir(exist_ok=True)
    
    # Собираем бота для заказа
    builder = BotBuilder(order_id=order_id)
    
    success = builder.build(
        bot_token="123456789:ABCdEFghIjKLmnoPQRstUVwxyz",
        enabled_modules=["catalog", "profile", "history", "reviews"],
        business_name="My Beauty Salon",
        config_data={
            "business_name": "My Beauty Salon"
        }
    )
    
    if success:
        download_url = builder.get_download_url()
        print(f"✅ Download: {download_url}")
        sys.exit(0)
    else:
        print("❌ Build failed!")
        sys.exit(1)
