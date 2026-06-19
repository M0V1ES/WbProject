# WbProject

Проект автоматизирует ежедневную выгрузку заказов из Wildberries API, сохраняет данные в CSV-файл и отправляет в Telegram сообщение с топ-3 артикулами по количеству заказов.

## Как работает проект

Процесс выполняется по цепочке:

```text
WbAPI
  ↓
получение заказов за вчерашний день
  ↓
форматирование нужных полей
  ↓
сохранение в CSV
  ↓
чтение данных из CSV
  ↓
подсчет топ-3 артикулов по количеству заказов
  ↓
отправка сообщения в Telegram
```

Проект использует только WbAPI.

## Какие данные сохраняются

В CSV сохраняются следующие поля:

| Поле | Описание |
|---|---|
| `date` | Дата заказа в формате `дд-мм-гггг` |
| `supplierArticle` | Артикул продавца |
| `subject` | Предмет товара из ответа WB |
| `is_canceled` | Статус отмены заказа |
| `priceWithDisc` | Цена с учетом скидки |

CSV-файл используется как простое локальное хранилище: после сохранения данных проект читает этот же CSV и уже на его основе считает топ-3 артикула.

## Структура проекта

```text
project/
  backend/
    main.py
    .env
    .env.example
    requirements.txt
    analytics.py
    telegram_notifier.py
    config.py
    csv_database.py
    utils.py
    WbClient.py
    reports/
```

Назначение основных файлов:

| Файл | Назначение                                          |
|---|-----------------------------------------------------|
| `main.py` | Главная точка входа, запускает весь процесс         |
| `config.py` | Загружает настройки из `.env`                       |
| `WbClient.py` | Получает заказы из WbAPI                           |
| `csv_database.py` | Сохраняет данные в CSV и читает их обратно          |
| `analytics.py` / `backend/analytics.py` | Считает топ-3 артикулов и формирует текст сообщения |
| `backend/telegram_notifier.py` | Отправляет сообщение в Telegram                     |
| `utils.py` | Работает с датами и форматированием даты            |
| `reports/` | Папка для CSV-отчетов                               |

## Переменные окружения

Создайте файл `.env` в корне проекта:

```env
WB_TOKEN=your_wildberries_api_token
WB_BASE_URL=https://statistics-api.wildberries.ru

TELEGRAM_BOT_TOKEN=your_telegram_bot_token
TELEGRAM_CHAT_ID=your_telegram_chat_id

REPORTS_DIR=reports
```

Описание переменных:

| Переменная | Описание                                              |
|---|-------------------------------------------------------|
| `WB_TOKEN` | Токен Wildberries API с доступом к разделу Statistics |
| `WB_BASE_URL` | Базовый URL WbAPI                                     |
| `TELEGRAM_BOT_TOKEN` | Токен Telegram-бота                                   |
| `TELEGRAM_CHAT_ID` | ID чата, куда отправлять сообщение                    |
| `REPORTS_DIR` | Папка для сохранения CSV-отчетов                      |


## Как получить Telegram Bot Token

1. Откройте Telegram.
2. Найдите бота `@BotFather`.
3. Создайте нового бота командой `/newbot`.
4. Скопируйте токен.
5. Вставьте его в `.env`:

```env
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
```

## Как получить TELEGRAM_CHAT_ID

Для личного чата:

1. Напишите своему боту `/start`.
2. Откройте в браузере:

```text
https://api.telegram.org/bot<TELEGRAM_BOT_TOKEN>/getUpdates
```

3. Найдите поле `chat.id`.
4. Укажите это значение в `.env`:

```env
TELEGRAM_CHAT_ID=123456789
```

## Установка

Создайте виртуальное окружение:

```powershell
python -m venv .venv
```

Активируйте его:

```powershell
.\.venv\Scripts\Activate.ps1
```

Установите зависимости:

```powershell
pip install -r requirements.txt
```

## Запуск вручную

Из папки backend/ проекта выполните:

```powershell
python main.py
```

После запуска проект:

1. Получит заказы за вчерашний день из WbAPI.
2. Отформатирует нужные поля.
3. Создаст CSV-файл в папке `reports`.
4. Прочитает данные из созданного CSV-файла.
5. Посчитает топ-3 артикула по количеству заказов.
6. Отправит сообщение в Telegram.

Пример CSV-файла:

```text
reports/orders_2026-06-18.csv
```

Пример сообщения:

```text
Топ-3 артикула по количеству заказов:
1. ART-001: 12
2. ART-002: 8
3. ART-003: 5
```

## Автоматический запуск каждый день

На Windows можно использовать "Планировщик заданий".

Что указать в планировщике:

Программа:

```text
C:\path\to\project\.venv\Scripts\python.exe
```

Аргументы:

```text
C:\path\to\project\main.py
```

Рабочая папка:

```text
C:\path\to\project
```

Расписание:

```text
каждый день утром, например в 09:00
```

Логика запуска:

```text
Планировщик заданий
  ↓
python main.py
  ↓
WB API
  ↓
CSV
  ↓
Telegram
```

## Основной сценарий в коде

`main.py` выполняет весь процесс:

```text
load_settings()
  ↓
get_yesterday()
  ↓
WbOrdersClient.get_orders()
  ↓
save_orders_to_csv()
  ↓
read_orders_from_csv()
  ↓
get_top_articles_by_orders()
  ↓
build_top_articles_message()
  ↓
TelegramNotifier.send_message()
```

## Важные детали

- Данные для аналитики считаются именно из CSV-файла.
- CSV используется как простое локальное хранилище.
- Telegram получает уже готовое сообщение.
- Проект использует только WbAPI.
- Название товара в проекте не подтягивается из карточек WB, потому что нет доступа к Content API.
- Поле `subject` используется как доступное описание товара из Statistics API.

## Возможные ошибки

### WB_TOKEN не задан

Ошибка:

```text
ValueError: Не задан WB_TOKEN
```

Проверьте, что в `.env` есть:

```env
WB_TOKEN=your_wildberries_api_token
```

### Telegram 400 Bad Request

Чаще всего проблема в `TELEGRAM_CHAT_ID`.

Проверьте:

- бот был запущен командой `/start`;
- бот добавлен в нужную группу;
- `chat_id` указан правильно;
- для группы используется отрицательный ID, если Telegram его так возвращает;
- текст сообщения не пустой.

### Telegram 401 Unauthorized

Скорее всего, неверный токен бота.

Проверьте:

```env
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
```

### Ошибка WB API 401

Скорее всего, неверный токен WB или у токена нет доступа к разделу Statistics.

Проверьте:

- токен скопирован полностью;
- токен активен;
- у токена есть доступ к категории `Statistics`;
- переменная `WB_TOKEN` указана в `.env`.

### Ошибка WB API 429

WB ограничивает частоту запросов. В клиенте есть повторные попытки и ожидание перед повтором, но при частых запусках можно все равно упереться в лимиты.

## Итог

Проект реализует ежедневный автоматизированный процесс:

```text
забрать данные из API → обработать → сохранить в CSV → прочитать CSV → посчитать топ-3 → уведомить команду в Telegram
```
