import os
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass()
class Settings:
    """
    Настройки приложения из переменных окружения.
    Attributes:
        wb_token: Токен для доступа к WbAPI.
        wb_base_url: Базовый URL WbAPI.
        reports_dir: Папка для сохранения CSV-отчетов.
        telegram_bot_token: Токен для телеграм бота
        telegram_chat_id: Уникальный идентификатор чата в телеграм
    """

    wb_token: str
    wb_base_url: str
    reports_dir: str
    telegram_bot_token: str
    telegram_chat_id: str


def load_settings() -> Settings:
    """
    Загружает настройки приложения из .env и переменных окружения.
    Returns:
        Объект Settings с настройками WbAPI и папкой для отчетов.
    Raises:
        ValueError: Если не задан обязательный WB_TOKEN.
    """

    load_dotenv()

    wb_token = os.getenv("WB_TOKEN")

    if not wb_token:
        raise ValueError("Не задан WB_TOKEN")

    return Settings(
        wb_token=wb_token,
        wb_base_url=os.getenv("WB_BASE_URL", "https://statistics-api.wildberries.ru"),
        reports_dir=os.getenv("REPORTS_DIR", "reports"),
        telegram_bot_token=os.getenv("TELEGRAM_BOT_TOKEN"),
        telegram_chat_id=os.getenv("TELEGRAM_CHAT_ID"),
    )
