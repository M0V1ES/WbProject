"""
Точка входа в ежедневный процесс обработки заказов WB.

Скрипт получает заказы из WbAPI, сохраняет их в CSV,
читает CSV как источник данных для аналитики и отправляет
топ-3 артикула по количеству заказов в Telegram.
"""

from pathlib import Path

from analytics import get_top_articles_by_orders, build_top_articles_message
from telegram_notifier import TelegramNotifier
from config import load_settings
from csv_database import read_orders_from_csv, save_orders_to_csv
from WbClient import WbOrdersClient, WbOrdersConfig
from utils import get_yesterday


def main() -> None:
    """
    Запускает ежедневный процесс выгрузки заказов WB и уведомления в Telegram.

    Процесс выполняет шаги:
    1. Загружает настройки из переменных окружения.
    2. Получает вчерашнюю дату для запроса к WB API.
    3. Загружает заказы из WB Statistics API.
    4. Сохраняет заказы в CSV-файл.
    5. Читает данные из созданного CSV-файла.
    6. Считает топ-3 артикула по количеству заказов.
    7. Отправляет результат в Telegram.
    """

    settings = load_settings()

    date_from = get_yesterday()

    wb_config = WbOrdersConfig(
        token=settings.wb_token,
        base_url=settings.wb_base_url,
    )

    with WbOrdersClient(wb_config) as wb:
        orders = wb.get_orders(date_from=date_from, flag=1)

    csv_path = Path(settings.reports_dir) / f"orders_{date_from}.csv"

    save_orders_to_csv(
        orders=orders,
        file_path=csv_path,
    )

    orders_from_csv = read_orders_from_csv(csv_path)
    top_articles = get_top_articles_by_orders(orders_from_csv)
    message = build_top_articles_message(top_articles)
    telegram = TelegramNotifier(
        bot_token=settings.telegram_bot_token,
        chat_id=settings.telegram_chat_id,
    )
    telegram.send_message(message)


if __name__ == "__main__":
    main()
