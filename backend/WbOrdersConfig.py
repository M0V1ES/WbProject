import time
from dataclasses import dataclass
from datetime import datetime
from typing import Any
import httpx


@dataclass
class WbOrdersConfig:
    token: str | None
    base_url: str | None
    timeout: int = 30
    max_retries: int = 3


class WbApiError(Exception):
    pass


class WbOrdersClient:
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
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()

    def close(self):
        self.client.close()

    def get_orders(
        self,
        date_from: str,
        flag: int = 0,
    ) -> list[dict[str, Any]]:
        orders = self._get(
            self.ORDERS_PATH,
            params={
                "dateFrom": date_from,
                "flag": flag,
            },
        )

        return [self._format_order(order) for order in orders]

    def _format_order(self, order: dict[str, Any]) -> dict[str, Any]:
        return {
            "date": self._format_date_for_csv(order.get("date")),
            "supplierArticle": order.get("supplierArticle"),
            "subject": order.get("subject"),
            "is_canceled": order.get("isCancel"),
            "priceWithDisc": order.get("priceWithDisc"),
        }

    def _format_date_for_csv(self, date_value: str | None) -> str | None:
        if not date_value:
            return None

        date_part = date_value[:10]
        parsed_date = datetime.strptime(date_part, "%Y-%m-%d").date()

        return parsed_date.strftime("%d-%m-%Y")

    def _get(
        self,
        path: str,
        params: dict[str, Any] | None = None,
    ) -> Any:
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
        value = (
            response.headers.get("X-Ratelimit-Retry")
            or response.headers.get("Retry-After")
            or "60"
        )

        try:
            return int(value)
        except ValueError:
            return 60
