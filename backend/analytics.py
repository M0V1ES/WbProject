from typing import Any, Counter


def get_top_articles_by_orders(
    orders: list[dict[str, Any]],
    limit: int = 3,
) -> list[tuple[str, int]]:
    """
    Считает топ артикулов по количеству заказов.
    Args:
        orders: Список заказов, прочитанных из CSV-файла.
        limit: Количество артикулов в итоговом топе.
    Returns:
        Список кортежей, где первый элемент — артикул, второй — количество заказов.
    """

    articles = [
        order["supplierArticle"] for order in orders if order.get("supplierArticle")
    ]

    counter = Counter(articles)

    return counter.most_common(limit)


def build_top_articles_message(
    top_articles: list[tuple[str, int]],
) -> str:
    """
    Формирует текст сообщения для Telegram с топом артикулов.
    Args:
        top_articles: Список артикулов и количества заказов.
    Returns:
        Готовый текст сообщения для отправки в Telegram.
    """

    if not top_articles:
        return "За вчера заказов не найдено."

    lines = ["Топ-3 артикула по количеству заказов:"]

    for index, (article, count) in enumerate(top_articles, start=1):
        lines.append(f"{index}. {article}: {count}")

    return "\n".join(lines)
