import time
from dataclasses import dataclass
from typing import Any
import httpx


@dataclass
class WbOrdersConfig:
    token: str
    baseUrl: str
    timeout: int = 30
    max_retries: int = 3


class WbApiError(Exception):
    pass


class WbOrdersClient:
    PATH = "/api/v1/supplier/orders"

    def __init__(self, config: WbOrdersConfig):
        self.config = config

        self.client = httpx.Client(
            base_url=config.baseUrl,
            timeout=config.timeout,
            headers={"Authorization": f"Bearer {config.token}"},
        )

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()

    def close(self):
        self.client.close()

    def get_orders(self, date_from: str, flag: int = 1) -> list[dict[str, Any]]:
        return self._get(
            self.PATH,
            params={
                "dateFrom": date_from,
                "flag": flag,
            },
        )

    def _get(self, path: str, params: dict) -> list[dict[str, Any]]:
        for attempt in range(self.config.max_retries + 1):
            response = self.client.get(path, params=params)
            if response.status_code == 429 and attempt < self.config.max_retries:
                wait_seconds = self._get_retry_after(response)
                time.sleep(wait_seconds)
                continue
            if response.status_code >= 500 and attempt < self.config.max_retries:
                time.sleep(2**attempt)
                continue
            if response.is_error:
                raise WbApiError(
                    f"Wb API Ошибка {response.status_code}: {response.text}"
                )
            return response.json()
        raise WbApiError("Wb API Вернул ошибку спутя несколько попыток")

    @staticmethod
    def _get_retry_after(response: httpx.Response) -> int:
        value = (
            response.headers.get("X-Ratelimit-Retry")
            or response.headers.get("Retry-After")
            or 60
        )
        try:
            return int(value)
        except ValueError:
            return 60
