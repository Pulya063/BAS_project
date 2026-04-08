from decimal import Decimal

from pydantic import BaseModel, ConfigDict

from app.schemas.customer import CustomerRead


class OrderItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    sku: str
    quantity: int
    price: Decimal
    discount: Decimal


class PaymentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    payment_type: str
    amount: Decimal


class OrderRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    external_order_id: str
    source_version: int
    status: str
    channel: str | None
    warehouse_code: str | None
    comment: str | None
    total_amount: Decimal
    customer: CustomerRead | None
    items: list[OrderItemRead]
    payments: list[PaymentRead]
