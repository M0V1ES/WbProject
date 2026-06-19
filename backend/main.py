import os
from datetime import date, timedelta
from dotenv import load_dotenv
from WbOrdersConfig import WbOrdersConfig
from WbClient import WbOrdersClient
from backend.writeCsv import save_orders_to_csv


def main() -> None:
    load_dotenv()

    token = os.getenv("WB_TOKEN")
    base_url = os.getenv(
        "WB_BASE_URL",
        "https://statistics-api.wildberries.ru",
    )

    if not token:
        raise ValueError("Не задан WB_TOKEN")

    config = WbOrdersConfig(
        token=token,
        base_url=base_url,
    )

    date_from = str(date.today() - timedelta(days=1))

    with WbOrdersClient(config) as wb:
        orders = wb.get_orders(date_from=date_from, flag=1)

    file_name = f"orders.csv"

    save_orders_to_csv(
        orders=orders,
        file_path=file_name,
    )


if __name__ == "__main__":
    main()
