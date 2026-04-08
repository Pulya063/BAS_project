# Рекомендована структура Python-проєкту

```text
app/
  api/
    routes/
      health.py
      crm_webhooks.py
      orders.py
  core/
    config.py
    db.py
    logging.py
  models/
    customer.py
    order.py
    reservation.py
    integration.py
  schemas/
    crm.py
    order.py
    customer.py
  repositories/
    orders.py
    customers.py
    queue.py
    stock.py
  services/
    order_service.py
    pricing_service.py
    reservation_service.py
    crm_import_service.py
    crm_export_service.py
    reconciliation_service.py
  workers/
    queue_worker.py
    retry_worker.py
  main.py
  worker.py
alembic/
tests/
```

## Що тут важливо
- `api` — тільки HTTP layer, без бізнес-логіки
- `services` — головна бізнесова логіка
- `repositories` — доступ до Postgres
- `models` — SQLAlchemy ORM
- `schemas` — Pydantic DTO
- `workers` — фонові інтеграційні задачі

Тобто якщо коротко, метод такий:
- router приймає payload;
- schema валідовує;
- service приймає рішення;
- repository пише в БД;
- worker робить фон.

Без цього проєкт дуже швидко перетвориться в звалище з 15 router-файлів по 800 рядків.
