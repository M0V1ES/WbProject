import csv
import os
from pathlib import Path
from typing import Any

FIELDNAMES = [
    "date",
    "supplierArticle",
    "subject",
    "is_canceled",
    "priceWithDisc",
]


def save_orders_to_csv(
    orders: list[dict[str, Any]],
    file_path: str | Path,
) -> Path:
    """
    Сохраняет заказы в CSV-файл.
    Args:
        orders: Список заказов в формате итогового отчета.
        file_path: Путь к CSV-файлу.
    Returns:
        Путь к сохраненному CSV-файлу.
    """

    file_path = Path(file_path)
    file_path.parent.mkdir(parents=True, exist_ok=True)

    temp_path = file_path.with_suffix(".tmp")

    with temp_path.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(orders)

    os.replace(temp_path, file_path)

    return file_path


def read_orders_from_csv(file_path: str | Path) -> list[dict[str, Any]]:
    """
    Читает заказы из CSV-файла.
    Args:
        file_path: Путь к CSV-файлу.
    Returns:
        Список заказов из CSV-файла.
    """

    file_path = Path(file_path)
    with file_path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        return list(reader)
