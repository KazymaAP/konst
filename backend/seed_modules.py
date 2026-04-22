"""
Скрипт для загрузки 100 модулей в БД
Использует данные из modules list
"""

from database import Database
import json

# Все 100 модулей с ценами и категориями
MODULES_DATA = [
    # Категория: Каталоги и витрины
    {"name": "Витрина услуг", "category": "Каталоги", "description": "Модуль для показа каталога услуг с ценами", "price": 1500, "file_name": "01_catalog.py"},
    {"name": "Портфолио работ", "category": "Каталоги", "description": "Галерея с примерами выполненных работ", "price": 2000, "file_name": "02_portfolio.py"},
    {"name": "Прайс-лист", "category": "Каталоги", "description": "Автоматический расчёт стоимости услуги", "price": 1800, "file_name": "03_pricelist.py"},
    {"name": "Меню ресторана", "category": "Каталоги", "description": "Цифровое меню ресторана/кафе", "price": 2500, "file_name": "04_menu.py"},
    {"name": "Товары с фото", "category": "Каталоги", "description": "Каталог товаров с изображениями", "price": 2000, "file_name": "05_products.py"},
    
    # Категория: Бронирование и запись
    {"name": "Запись на приём", "category": "Бронирование", "description": "Система записи клиентов к специалисту", "price": 3000, "file_name": "06_booking.py"},
    {"name": "Календарь доступности", "category": "Бронирование", "description": "Интерактивный календарь для выбора времени", "price": 2500, "file_name": "07_calendar.py"},
    {"name": "Управление сеансами", "category": "Бронирование", "description": "Контроль сеансов и расписаний", "price": 3500, "file_name": "08_sessions.py"},
    {"name": "Автоматические напоминания", "category": "Бронирование", "description": "Напоминания о записях за день до", "price": 1500, "file_name": "09_reminders.py"},
    {"name": "Система очереди", "category": "Бронирование", "description": "Управление очередью клиентов", "price": 2000, "file_name": "10_queue.py"},
    
    # Категория: Платежи и финансы
    {"name": "Приём платежей", "category": "Платежи", "description": "Интеграция с платёжными системами", "price": 5000, "file_name": "11_payments.py"},
    {"name": "Счета и квитанции", "category": "Платежи", "description": "Автоматизированная выписка счетов", "price": 2500, "file_name": "12_invoices.py"},
    {"name": "Финансовая статистика", "category": "Платежи", "description": "Аналитика доходов и расходов", "price": 3000, "file_name": "13_finance.py"},
    {"name": "Управление подписками", "category": "Платежи", "description": "Система подписок и автоплатежей", "price": 4000, "file_name": "14_subscriptions.py"},
    {"name": "Рассчёт налогов", "category": "Платежи", "description": "Автоматический расчёт НДС и налогов", "price": 2000, "file_name": "15_taxes.py"},
    
    # Категория: CRM и клиенты
    {"name": "Управление контактами", "category": "CRM", "description": "Централизованная база контактов", "price": 2500, "file_name": "16_contacts.py"},
    {"name": "История взаимодействия", "category": "CRM", "description": "Логирование всех контактов с клиентом", "price": 2000, "file_name": "17_history.py"},
    {"name": "Профиль клиента", "category": "CRM", "description": "Детальная информация о клиенте", "price": 1500, "file_name": "18_profile.py"},
    {"name": "Сегментация клиентов", "category": "CRM", "description": "Разделение клиентов по группам", "price": 3000, "file_name": "19_segments.py"},
    {"name": "Анализ поведения", "category": "CRM", "description": "Аналитика поведения клиентов", "price": 3500, "file_name": "20_analytics.py"},
    
    # Категория: Маркетинг
    {"name": "Рассылка сообщений", "category": "Маркетинг", "description": "Массовая рассылка клиентам", "price": 2000, "file_name": "21_mailing.py"},
    {"name": "Реферальная программа", "category": "Маркетинг", "description": "Система привлечения новых клиентов", "price": 2500, "file_name": "22_referral.py"},
    {"name": "Промокоды и купоны", "category": "Маркетинг", "description": "Управление промокодами и скидками", "price": 2000, "file_name": "23_promocodes.py"},
    {"name": "Лояльность и баллы", "category": "Маркетинг", "description": "Программа накопления бонусов", "price": 3000, "file_name": "24_loyalty.py"},
    {"name": "Сезонные акции", "category": "Маркетинг", "description": "Управление праздничными акциями", "price": 1500, "file_name": "25_promotions.py"},
    
    # Категория: Уведомления
    {"name": "SMS-уведомления", "category": "Уведомления", "description": "Отправка СМС клиентам", "price": 2000, "file_name": "26_sms.py"},
    {"name": "Email-рассылка", "category": "Уведомления", "description": "Отправка писем и рассылок", "price": 1500, "file_name": "27_email.py"},
    {"name": "Push-уведомления", "category": "Уведомления", "description": "Отправка пуш-уведомлений", "price": 1800, "file_name": "28_push.py"},
    {"name": "Уведомления в Telegram", "category": "Уведомления", "description": "Прямые сообщения в Telegram", "price": 1000, "file_name": "29_notifications.py"},
    {"name": "Планировщик сообщений", "category": "Уведомления", "description": "Отправка сообщений по расписанию", "price": 2500, "file_name": "30_scheduler.py"},
    
    # Категория: Аналитика
    {"name": "Статистика продаж", "category": "Аналитика", "description": "Отчёты о продажах и доходах", "price": 2500, "file_name": "31_sales.py"},
    {"name": "Поведение пользователей", "category": "Аналитика", "description": "Аналитика действий в боте", "price": 3000, "file_name": "32_behavior.py"},
    {"name": "Воронка конверсии", "category": "Аналитика", "description": "Отслеживание пути клиента", "price": 3500, "file_name": "33_funnel.py"},
    {"name": "Графики и диаграммы", "category": "Аналитика", "description": "Визуализация аналитических данных", "price": 2000, "file_name": "34_charts.py"},
    {"name": "Экспорт отчётов", "category": "Аналитика", "description": "Сохранение отчётов в Excel/PDF", "price": 1500, "file_name": "35_exports.py"},
    
    # Категория: Управление командой
    {"name": "Управление сотрудниками", "category": "Команда", "description": "Учёт сотрудников и их прав", "price": 3000, "file_name": "36_employees.py"},
    {"name": "График работы", "category": "Команда", "description": "Расписание и отпуска сотрудников", "price": 2500, "file_name": "37_schedule.py"},
    {"name": "Система задач", "category": "Команда", "description": "Распределение и отслеживание задач", "price": 3500, "file_name": "38_tasks.py"},
    {"name": "Коммуникация команды", "category": "Команда", "description": "Чат и уведомления для команды", "price": 2000, "file_name": "39_team_chat.py"},
    {"name": "Отчёты сотрудников", "category": "Команда", "description": "Отчёты о работе каждого", "price": 2000, "file_name": "40_reports.py"},
    
    # Категория: Образование
    {"name": "Курсы и обучение", "category": "Образование", "description": "Система онлайн-курсов", "price": 5000, "file_name": "41_courses.py"},
    {"name": "Тесты и квизы", "category": "Образование", "description": "Создание и проведение тестов", "price": 3000, "file_name": "42_quizzes.py"},
    {"name": "Сертификаты", "category": "Образование", "description": "Выдача сертификатов по курсам", "price": 2500, "file_name": "43_certificates.py"},
    {"name": "Прогресс обучения", "category": "Образование", "description": "Отслеживание прогресса студента", "price": 2000, "file_name": "44_progress.py"},
    {"name": "Домашние задания", "category": "Образование", "description": "Управление заданиями и проверка", "price": 3000, "file_name": "45_homework.py"},
    
    # Категория: Связь с клиентами
    {"name": "Чат поддержки", "category": "Поддержка", "description": "Система техподдержки клиентов", "price": 3000, "file_name": "46_support.py"},
    {"name": "Автоответы", "category": "Поддержка", "description": "Автоматические ответы на вопросы", "price": 2000, "file_name": "47_autoresponse.py"},
    {"name": "Ticket система", "category": "Поддержка", "description": "Управление обращениями и заявками", "price": 2500, "file_name": "48_tickets.py"},
    {"name": "FAQ база знаний", "category": "Поддержка", "description": "База часто задаваемых вопросов", "price": 1500, "file_name": "49_faq.py"},
    {"name": "Голосовые вызовы", "category": "Поддержка", "description": "Интеграция с VoIP для звонков", "price": 4000, "file_name": "50_voip.py"},
    
    # Категория: Логистика
    {"name": "Управление доставкой", "category": "Логистика", "description": "Отслеживание доставок товаров", "price": 3500, "file_name": "51_delivery.py"},
    {"name": "Трекинг посылок", "category": "Логистика", "description": "Отслеживание в реальном времени", "price": 2500, "file_name": "52_tracking.py"},
    {"name": "Адреса и маршруты", "category": "Логистика", "description": "Управление адресами доставки", "price": 2000, "file_name": "53_routes.py"},
    {"name": "Страховка доставки", "category": "Логистика", "description": "Управление страховками", "price": 2000, "file_name": "54_insurance.py"},
    {"name": "Интеграция с курьерами", "category": "Логистика", "description": "Подключение служб доставки", "price": 3000, "file_name": "55_couriers.py"},
    
    # Категория: Салоны и SPA
    {"name": "Запись в салон", "category": "Салоны", "description": "Система записи клиентов", "price": 3000, "file_name": "56_salon_booking.py"},
    {"name": "Карточка постоянного клиента", "category": "Салоны", "description": "Система скидок для постоянных", "price": 2000, "file_name": "57_loyalty_card.py"},
    {"name": "Услуги и мастера", "category": "Салоны", "description": "Управление услугами и мастерами", "price": 2500, "file_name": "58_services.py"},
    {"name": "Отзывы и рейтинги", "category": "Салоны", "description": "Система отзывов клиентов", "price": 2000, "file_name": "59_reviews.py"},
    {"name": "До и после", "category": "Салоны", "description": "Галерея трансформаций клиентов", "price": 1500, "file_name": "60_transformations.py"},
    
    # Категория: Рестораны
    {"name": "Онлайн заказ", "category": "Рестораны", "description": "Система заказа еды", "price": 4000, "file_name": "61_food_order.py"},
    {"name": "Доставка еды", "category": "Рестораны", "description": "Управление доставкой блюд", "price": 3000, "file_name": "62_food_delivery.py"},
    {"name": "Бронирование столика", "category": "Рестораны", "description": "Система бронирования мест", "price": 2500, "file_name": "63_table_booking.py"},
    {"name": "Меню с аллергиями", "category": "Рестораны", "description": "Помощь в выборе блюд", "price": 2000, "file_name": "64_allergies.py"},
    {"name": "Программа лояльности", "category": "Рестораны", "description": "Накопление баллов за покупки", "price": 3000, "file_name": "65_restaurant_loyalty.py"},
    
    # Категория: Недвижимость
    {"name": "Каталог объектов", "category": "Недвижимость", "description": "Каталог квартир и домов", "price": 3500, "file_name": "66_real_estate.py"},
    {"name": "Виртуальный тур", "category": "Недвижимость", "description": "3D тур по квартире", "price": 5000, "file_name": "67_virtual_tour.py"},
    {"name": "Расчёт ипотеки", "category": "Недвижимость", "description": "Калькулятор ипотечных платежей", "price": 2000, "file_name": "68_mortgage.py"},
    {"name": "Управление объявлениями", "category": "Недвижимость", "description": "Публикация и редактирование", "price": 2500, "file_name": "69_listings.py"},
    {"name": "Показы объектов", "category": "Недвижимость", "description": "График показов и экскурсий", "price": 2500, "file_name": "70_viewings.py"},
    
    # Категория: Автомобили
    {"name": "Каталог машин", "category": "Автомобили", "description": "Каталог доступных автомобилей", "price": 3500, "file_name": "71_cars.py"},
    {"name": "Тест-драйв", "category": "Автомобили", "description": "Запись на тест-драйв", "price": 2500, "file_name": "72_test_drive.py"},
    {"name": "Кредит и лизинг", "category": "Автомобили", "description": "Расчёт кредита на авто", "price": 3000, "file_name": "73_credit.py"},
    {"name": "Техническое обслуживание", "category": "Автомобили", "description": "Запись на ТО", "price": 2000, "file_name": "74_maintenance.py"},
    {"name": "История ремонтов", "category": "Автомобили", "description": "Логирование всех ремонтов", "price": 2000, "file_name": "75_repairs.py"},
    
    # Категория: Фитнес
    {"name": "Расписание тренировок", "category": "Фитнес", "description": "График групповых занятий", "price": 2500, "file_name": "76_schedule.py"},
    {"name": "Персональный тренер", "category": "Фитнес", "description": "Система работы с тренерами", "price": 3000, "file_name": "77_trainer.py"},
    {"name": "Программы тренировок", "category": "Фитнес", "description": "Персональные программы", "price": 3500, "file_name": "78_programs.py"},
    {"name": "Питание и рецепты", "category": "Фитнес", "description": "Система меню и рецептов", "price": 2500, "file_name": "79_nutrition.py"},
    {"name": "Результаты и прогресс", "category": "Фитнес", "description": "Отслеживание результатов", "price": 2000, "file_name": "80_results.py"},
    
    # Категория: Медицина
    {"name": "Запись к врачу", "category": "Медицина", "description": "Система записи к специалистам", "price": 3500, "file_name": "81_doctor_booking.py"},
    {"name": "Электронная карта пациента", "category": "Медицина", "description": "Хранение истории болезни", "price": 4000, "file_name": "82_patient_card.py"},
    {"name": "Рецепты и лекарства", "category": "Медицина", "description": "Управление рецептами", "price": 2500, "file_name": "83_prescriptions.py"},
    {"name": "Результаты анализов", "category": "Медицина", "description": "Загрузка и просмотр результатов", "price": 2000, "file_name": "84_analysis.py"},
    {"name": "Консультации онлайн", "category": "Медицина", "description": "Видеоконсультации с врачами", "price": 4000, "file_name": "85_consultations.py"},
    
    # Категория: Красота
    {"name": "Галерея работ", "category": "Красота", "description": "Портфолио мастера", "price": 2000, "file_name": "86_gallery.py"},
    {"name": "Каталог услуг", "category": "Красота", "description": "Полный прайс услуг", "price": 2000, "file_name": "87_services_list.py"},
    {"name": "Расписание мастера", "category": "Красота", "description": "Расписание свободного времени", "price": 2500, "file_name": "88_master_schedule.py"},
    {"name": "Рекомендации", "category": "Красота", "description": "Подбор услуг по типу", "price": 2500, "file_name": "89_recommendations.py"},
    {"name": "Уход за внешностью", "category": "Красота", "description": "Советы по уходу после процедур", "price": 1500, "file_name": "90_care_tips.py"},
    
    # Категория: Прочее
    {"name": "Опросы и голосования", "category": "Прочее", "description": "Создание опросов", "price": 1500, "file_name": "91_polls.py"},
    {"name": "Игры и конкурсы", "category": "Прочее", "description": "Интерактивные игры и розыгрыши", "price": 2500, "file_name": "92_games.py"},
    {"name": "Медиа контент", "category": "Прочее", "description": "Загрузка видео и подкастов", "price": 3000, "file_name": "93_media.py"},
    {"name": "Встроенные формы", "category": "Прочее", "description": "Анкеты и опросники", "price": 1500, "file_name": "94_forms.py"},
    {"name": "Интеграция с услугами", "category": "Прочее", "description": "Подключение внешних сервисов", "price": 4000, "file_name": "95_integrations.py"},
    {"name": "Язык и переводы", "category": "Прочее", "description": "Многоязычный интерфейс", "price": 2500, "file_name": "96_languages.py"},
    {"name": "Система уведомлений", "category": "Прочее", "description": "Управление всеми уведомлениями", "price": 2000, "file_name": "97_alerts.py"},
    {"name": "Безопасность", "category": "Прочее", "description": "Шифрование и защита данных", "price": 3000, "file_name": "98_security.py"},
    {"name": "Резервные копии", "category": "Прочее", "description": "Автоматическое резервное копирование", "price": 1500, "file_name": "99_backup.py"},
    {"name": "Техническая поддержка", "category": "Прочее", "description": "Поддержка и консультации", "price": 2000, "file_name": "100_support.py"},
]

def seed_modules() -> None:
    """Загрузить модули в БД"""
    # Путь к БД
    db_path = "data/bot.db"
    db = Database(db_path)
    
    # Загрузить
    try:
        db.seed_modules(MODULES_DATA)
        print(f"✅ Успешно загружено {len(MODULES_DATA)} модулей")
    except Exception as e:
        print(f"❌ Ошибка: {e}")

if __name__ == "__main__":
    seed_modules()
