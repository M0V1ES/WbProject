import time
from dataclasses import dataclass
from typing import Any

import httpx

from utils import format_date_for_csv


@dataclass()
class WbOrdersConfig:
    """Настройки клиента WbAPI.
    Attributes:
        token:Токен для WbAPI.
        base_url:Ссылка для запроса.
        timeout:Время до ошибки.
        max_retries:Количество попыток.
    """

    token: str
    base_url: str
    timeout: int = 30
    max_retries: int = 3


class WbApiError(Exception):
    pass


class WbOrdersClient:
    """Клиент для получения заказов из WbAPI."""

    ORDERS_PATH = "/api/v1/supplier/orders"

    def __init__(self, config: WbOrdersConfig):
        self.config = config

        self.client = httpx.Client(
            base_url=self.config.base_url,
            timeout=self.config.timeout,
            headers={
                "Authorization": self.config.token,
                "Accept": "application/json",
            },
        )

    def __enter__(self):
        """Вход для контекстного менеджера."""
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        """Выход для контекстного менеджера."""
        self.close()

    def close(self) -> None:
        """Закрыть HTTP-клиент при выходе из контекстного менеджера."""
        self.client.close()

    def get_orders(
        self,
        date_from: str,
        flag: int = 1,
    ) -> list[dict[str, Any]]:
        """
        Получает заказы из WbAPI и возвращает их в формате для CSV.

        Args:
            date_from: Дата начала периода.
            flag: Режим получения заказов по правилам WbAPI.

        Returns:
            date:Дата формата(дд-мм-гггг).
            supplierArticle:Артикул продавца.
            subject:Предметы.
            is_canceled:Статус(Отмена или нет).
            priceWithDisc:Цена после всех скидок с WB кошельком.
        """

        orders = self._get(
            self.ORDERS_PATH,
            params={
                "dateFrom": date_from,
                "flag": flag,
            },
        )

        return [self._format_order(order) for order in orders]

    def _format_order(self, order: dict[str, Any]) -> dict[str, Any]:
        """Преобразует в формат итогового CSV.
         Args:
             order:Ответ WbAPI.
        Returns:
            Словарь с датой, артикулом, предметом, статусом отмены и суммой.
        """

        return {
            "date": format_date_for_csv(order.get("date")),
            "supplierArticle": order.get("supplierArticle"),
            "subject": order.get("subject"),
            "is_canceled": order.get("isCancel"),
            "priceWithDisc": order.get("priceWithDisc"),
        }

    def _get(
        self,
        path: str,
        params: dict[str, Any] | None = None,
    ) -> Any:
        """
        Выполняет GET-запрос к WbAPI с повторами при временных ошибках.
        Args:
            path: Путь API-ручки.
            params: Query-параметры запроса.
        Returns:
            JSON-ответ WbAPI.
        Raises:
            WbApiError: Если WbAPI вернул ошибку или запрос не удался после повторов.
        """
        for attempt in range(self.config.max_retries + 1):
            response = self.client.get(
                path,
                params=params,
            )

            if response.status_code == 429 and attempt < self.config.max_retries:
                wait_seconds = self._get_retry_after(response)
                time.sleep(wait_seconds)
                continue

            if response.status_code >= 500 and attempt < self.config.max_retries:
                time.sleep(2**attempt)
                continue

            if response.is_error:
                raise WbApiError(
                    f"WB API error {response.status_code}: {response.text}"
                )

            return response.json()

        raise WbApiError("WB API request failed after retries")

    def _get_retry_after(self, response: httpx.Response) -> int:
        """
        Получает время ожидания перед повтором запроса.
        Args:
            response: Ответ WbAPI с кодом 429.
        Returns:
            Количество секунд ожидания.
        """
        value = (
            response.headers.get("X-Ratelimit-Retry")
            or response.headers.get("Retry-After")
            or "60"
        )

        try:
            return int(value)
        except ValueError:
            return 60
