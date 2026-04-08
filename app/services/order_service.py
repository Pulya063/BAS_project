from sqlalchemy.orm import Session

from app.repositories.order_repository import OrderRepository
from app.schemas.crm import CRMOrderPayload


class OrderService:
    def __init__(self, db: Session) -> None:
        self.repository = OrderRepository(db)

    def create_or_update_from_crm(self, *, payload: CRMOrderPayload, customer_id: int | None):
        items = [
            {
                "sku": item.sku,
                "quantity": item.qty,
                "price": item.price,
                "discount": item.discount,
            }
            for item in payload.items
        ]
        payments = [
            {
                "payment_type": payment.type,
                "amount": payment.amount,
            }
            for payment in payload.payments
        ]
        return self.repository.create_or_update(
            external_order_id=payload.external_order_id,
            source_version=payload.version,
            status=payload.status,
            channel=payload.channel,
            warehouse_code=payload.warehouse_code,
            comment=payload.comment,
            customer_id=customer_id,
            items=items,
            payments=payments,
        )
