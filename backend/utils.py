from datetime import datetime, date, timedelta


def get_yesterday():
    """Получает вчерашнюю дату формата date"""
    return date.today() - timedelta(days=1)


def format_date_for_csv(date_value: str | None) -> str | None:
    """
    Преобразует дату из ответа WB API в формат для CSV.

    Было:
    2026-06-18T12:34:56

    Стало:
    18-06-2026
    """

    if not date_value:
        return None

    try:
        date_part = date_value[:10]
        parsed_date = datetime.strptime(date_part, "%Y-%m-%d").date()
    except ValueError:
        return date_value

    return parsed_date.strftime("%d-%m-%Y")
