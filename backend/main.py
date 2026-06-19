from pathlib import Path

from config import load_settings
from csv_database import read_orders_from_csv, save_orders_to_csv
from WbClient import WbOrdersClient, WbOrdersConfig
from utils import get_yesterday


def main() -> None:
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


if __name__ == "__main__":
    main()
