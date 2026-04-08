from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, EmailStr


class CRMCustomerPayload(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    external_id: str | None = None
    full_name: str
    phone: str | None = None
    email: EmailStr | None = None


class CRMOrderItemPayload(BaseModel):
    sku: str
    qty: int
    price: Decimal
    discount: Decimal = Decimal("0.00")


class CRMPaymentPayload(BaseModel):
    type: str
    amount: Decimal


class CRMOrderPayload(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    message_id: str
    external_order_id: str
    version: int = 1
    created_at: datetime | None = None
    channel: str | None = None
    status: str = "new"
    warehouse_code: str | None = None
    customer: CRMCustomerPayload
    items: list[CRMOrderItemPayload]
    payments: list[CRMPaymentPayload] = []
    comment: str | None = None
