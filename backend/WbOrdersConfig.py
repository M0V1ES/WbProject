from dataclasses import dataclass


@dataclass
class WbOrdersConfig:
    token: str | None
    base_url: str | None
    timeout: int = 30
    max_retries: int = 3
