# BAS Retail Automation Service

Python-сервіс для автоматизації обліку в рітейлі навколо BAS Рітейл.

По факту це backend-шар, який стоїть між CRM, складськими процесами і обліковим контуром.  
Основна задача сервісу: не дати замовленням, резервам, статусам і клієнтам жити окремими життями в різних системах.

Що сервіс зараз покриває:
- прийом замовлень із CRM через webhook;
- постановку в інтеграційну чергу;
- ідемпотентну обробку повідомлень;
- створення або оновлення клієнта;
- створення або оновлення замовлення;
- базове резервування товару по складу;
- журнал інтеграційних подій;
- outbox-події для зворотної інтеграції;
- окремий worker для фонової обробки.

Не зовсім покриває, але каркас уже є:
- складні знижки/акції;
- часткові повернення і складна логіка оплат;
- повноцінний CRM export flow;
- реальні інтеграції з BAS API / HTTP / message broker;
- нормальна reconciliation-аналітика, не тільки заготовки.

## Технології
- `Python 3.12`
- `FastAPI`
- `SQLAlchemy 2.x`
- `Alembic`
- `PostgreSQL`
- `Docker`

Для локального старту за замовчуванням використовується `SQLite`, щоб проєкт можна було підняти без окремого сетапу Postgres.  
Для нормального середовища, ясно, краще одразу йти в Postgres.

## Структура проєкту
```text
app/
  api/            HTTP routes
  core/           config, db, logging
  models/         SQLAlchemy ORM models
  repositories/   доступ до БД
  schemas/        Pydantic DTO
  services/       бізнес-логіка
  workers/        фонові процеси
  main.py         FastAPI app
  worker.py       worker entrypoint
alembic/          migration environment
tests/            базові тести
main.py           локальна точка запуску
docker-compose.yml
Dockerfile
pyproject.toml
```

## Основні бізнес-сутності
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

Тобто архітектурно тут ідея така:
- API приймає payload;
- кладе його в `integration_queue`;
- worker забирає пакет;
- сервіси створюють/оновлюють клієнта, замовлення, резерв;
- результат фіксується в аудиті і outbox.

## Поточні endpoints
- `GET /health` — перевірка, що сервіс живий
- `POST /crm/orders` — прийом замовлення з CRM
- `GET /orders/{id}` — отримання замовлення

## Швидкий локальний запуск
### 1. Встановити залежності
```bash
pip install -e .[dev]
```

### 2. Запустити API
```bash
python main.py
```

Після цього сервіс буде доступний на:
- [http://localhost:8000/health](http://localhost:8000/health)
- [http://localhost:8000/docs](http://localhost:8000/docs)

### 3. Запустити worker
Окремим процесом:
```bash
python -m app.worker
```

## Запуск через Docker
```bash
docker compose up --build
```

Compose піднімає:
- `app`
- `worker`
- `postgres`

## База даних
### Локально
За замовчуванням:
```env
DATABASE_URL=sqlite:///./local.db
```

### Через Postgres
Можна використати `.env.example` як основу.

Приклад:
```env
DATABASE_URL=postgresql+psycopg://bas_user:bas_password@postgres:5432/bas_retail
```

## Міграції
Alembic уже доданий.

Запуск міграцій:
```bash
alembic upgrade head
```

Зараз є initial migration, але для локального dev застосунок ще й сам створює таблиці на старті.  
Це трохи компромісне рішення, так. Для production я б лишав тільки Alembic.

## Як виглядає типовий потік
1. CRM відправляє `POST /crm/orders`
2. payload потрапляє в `integration_queue`
3. worker читає пакет
4. перевіряє `processed_messages`
5. створює або знаходить клієнта
6. створює або оновлює замовлення
7. пробує поставити резерв
8. пише `audit_log`, `integration_attempts`, `outbox_events`
9. якщо щось пішло не так:
   - технічна помилка -> `retry`
   - бізнес-конфлікт -> `manual_review`

## Тести
Базові тести є в `tests/`.

Запуск:
```bash
pytest
```

Поки це саме стартові smoke-тести:
- healthcheck;
- прийом CRM webhook.

## Що тут ще сире
- логіка реального списання/оновлення залишків;
- часткові відвантаження;
- повернення;
- нормальний export статусів назад у CRM;
- auth, roles, admin API;
- реальна інтеграція з BAS, а не тільки внутрішній backend-контур;
- складні правила ціноутворення і акцій.

## Важливий момент
У репозиторії ще лишились `docs/` і частина `src/` з попереднього етапу дизайну/планування під BAS-модулі.  
Зараз source of truth для runnable backend-а — це саме `app/`, `alembic/`, `tests/`, `main.py`, `pyproject.toml`, `docker-compose.yml`.

Тобто якщо коротко:
- хочеш запускати сервіс -> дивишся в `app/`
- хочеш дивитись planning/архітектурні замітки -> дивишся в `docs/`

## Найближчі нормальні кроки
- додати справжній export worker у CRM;
- добити reservation/reconciliation flows;
- покрити інтеграційними тестами чергу і worker;
- винести конфіг складів, статусів і payment mapping у таблиці/настройки;
- додати auth і технічні admin endpoints.
