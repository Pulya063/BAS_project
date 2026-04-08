# Python стек для сервісу автоматизації рітейлу

Нижче вже більш приземлений варіант, якщо ми робимо не "логіку в BAS", а окремий backend-сервіс, який стоїть поруч з BAS/CRM і керує інтеграцією, чергами, логами, звірками, частиною правил і технічними процесами.

## Базовий стек
- `Python 3.12`
- `FastAPI` — API для CRM/webhook/admin endpoints
- `SQLAlchemy 2.x` — ORM і робота з Postgres
- `Alembic` — міграції
- `PostgreSQL 16` — основна БД
- `Docker` + `docker compose` — локальний запуск і деплойний baseline

Я б саме так і брав. Не Django, бо тут не потрібен важкий монолітний адмінський комбайн. Не Flask, бо доведеться руками добирати те, що FastAPI уже дає з коробки нормально.

## Що ще треба реально, не для краси

### API і валідація
- `pydantic-settings` — конфіг через env
- `orjson` — швидка серіалізація JSON
- `httpx` — клієнт для CRM/BAS API

### База і транзакції
- `psycopg[binary]` — драйвер Postgres
- `sqlalchemy-utils` — не обов'язково, але інколи зручно

### Черги / фонові задачі
Тут є 2 варіанти:

1. Простий старт:
- SQL-based queue в Postgres
- фоновий worker всередині сервісу

2. Нормальніше, якщо навантаження буде рости:
- `Celery` + `Redis`

Для цього проєкту я б стартував без Celery, чесно. Через таблицю `integration_queue` і окремий worker-процес. Менше магії, простіше дебажити. Якщо потім буде багато інтеграцій і тяжкі джоби, тоді вже Redis/Celery або Dramatiq.

### Логи, моніторинг, стабільність
- `structlog` або стандартний `logging` + json formatter
- `sentry-sdk` — збір помилок
- `prometheus-client` — метрики
- `tenacity` — retry для зовнішніх запитів

### Тести
- `pytest`
- `pytest-asyncio`
- `pytest-cov`
- `factory-boy` або `polyfactory`
- `testcontainers` або окремий test docker compose

### Якість коду
- `ruff`
- `black` або тільки `ruff format`
- `mypy`
- `pre-commit`

## Які модулі сервісу я б робив на Python
- `api` — прийом webhook/request від CRM
- `integration` — клієнти зовнішніх систем, retry, mapping
- `orders` — замовлення, статуси, ідемпотентність
- `customers` — клієнти і грубий дедуп
- `warehouse` — залишки, резерви, звірки
- `sync` — worker-и і scheduler jobs
- `audit` — лог подій, інтеграційні помилки
- `common` — конфіг, базові типи, exceptions, utils

## Методи/підходи, які тут реально потрібні

### 1. Idempotency
Для вхідних webhook або пакетів з CRM.

Що робимо:
- беремо `external_order_id + version` або `message_id`;
- зберігаємо в таблиці `processed_messages`;
- повторний пакет не обробляємо вдруге.

Без цього буде дублювання замовлень/статусів. Це не "можна потім", це майже must have.

### 2. Outbox / Inbox pattern
Щоб не втрачати події при обміні.

Як мінімум:
- `inbox_messages` — те, що прийшло від CRM;
- `outbox_events` — те, що маємо відправити в CRM/BAS;
- worker обробляє ці таблиці незалежно від API-запиту.

Це дуже корисно. Не ідеальна шина подій, але вже не хаос.

### 3. Unit of Work / transaction boundary
Для створення замовлення, резерву, запису в outbox.

Сценарій:
- створили/оновили клієнта;
- створили замовлення;
- створили резерв;
- записали подію експорту;
- все в одній транзакції.

Якщо щось впало посередині, не маємо напівживого стану.

### 4. Repository + Service layer
Без фанатизму, але корисно.

Я б не ховав SQLAlchemy зовсім від світу, але розділив би:
- `repositories` — запити до БД;
- `services` — бізнес-правила;
- `schemas` — API DTO;
- `models` — ORM.

Тобто не чиста академія, але й не "все в router.py".

### 5. Retry policy
Для CRM/BAS HTTP інтеграції.

Підхід:
- технічні помилки: retry з backoff;
- бізнес-помилки: одразу в `manual_review`;
- ліміт retry, наприклад 5;
- остання помилка і payload зберігаються в БД.

### 6. Optimistic locking / version control
Для оновлення замовлень.

Якщо CRM прислала стару версію замовлення, ми її не повинні накотити поверх новішої.  
Тому:
- зберігаємо `source_version`;
- апдейтимо тільки якщо версія новіша.

### 7. Mapping layer
Окремий шар мапінгу CRM -> internal DTO -> BAS payload.

Це критично, бо якщо мапінг розмазати по коду, він потім ніколи нормально не переробиться.

### 8. Scheduled reconciliation
Окремі методи на звірку:
- завислі повідомлення;
- осиротілі резерви;
- розсинхрон залишків;
- дублікати клієнтів;
- замовлення без зворотного підтвердження.

## Які таблиці потрібні на старті
- `customers`
- `orders`
- `order_items`
- `payments`
- `warehouses`
- `stock_balances`
- `stock_reservations`
- `integration_queue`
- `integration_attempts`
- `processed_messages`
- `outbox_events`
- `manual_review_cases`
- `audit_log`

## Що можна свідомо не брати одразу
- Kafka/RabbitMQ
- Celery, якщо черга невелика
- Elasticsearch
- складний event sourcing
- GraphQL
- окремий config service

Бо для першої версії це просто переускладнення.

## Що я б радив по архітектурі Python-сервісу
- синхронний FastAPI + окремий worker-процес — нормальний старт;
- якщо зовнішніх HTTP-викликів дуже багато, можна піти в async stack;
- SQLAlchemy 2.0 стиль;
- міграції тільки через Alembic, без "створили руками в базі";
- всі критичні інтеграційні події пишемо в Postgres.

## Якщо коротко по бібліотеках
Мінімальний practical набор:
- `fastapi`
- `uvicorn`
- `sqlalchemy`
- `alembic`
- `psycopg[binary]`
- `pydantic-settings`
- `httpx`
- `orjson`
- `tenacity`
- `structlog`
- `sentry-sdk`
- `prometheus-client`
- `pytest`
- `pytest-asyncio`
- `ruff`
- `mypy`

Цього вже вистачить, щоб не соромно стартанути.
