import httpx


class TelegramNotifier:

    def __init__(self, bot_token: str, chat_id: str, timeout: int = 30) -> None:
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.timeout = timeout
        self.base_url = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"

    def send_message(self, text: str) -> None:
        response = httpx.post(
            self.base_url,
            json={"chat_id": self.chat_id, "text": text},
            timeout=self.timeout,
        )
        if response.is_error:
            raise RuntimeError(
                f"Telegram API error {response.status_code}: {response.text}"
            )
