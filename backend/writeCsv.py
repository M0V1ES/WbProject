import csv
from typing import Any


def save_orders_to_csv(
    orders: list[dict[str, Any]],
    file_path: str,
) -> None:
    fieldnames = [
        "date",
        "supplierArticle",
        "subject",
        "is_canceled",
        "priceWithDisc",
    ]

    with open(file_path, mode="w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)

        writer.writeheader()
        writer.writerows(orders)


def read_orders_from_csv(file_path: str) -> list[dict[str, Any]]:
    with open(file_path, mode="r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        return list(reader)
