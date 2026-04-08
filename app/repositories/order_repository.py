from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.order import Order, OrderItem, Payment


class OrderRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, order_id: int) -> Order | None:
        stmt = (
            select(Order)
            .options(selectinload(Order.customer), selectinload(Order.items), selectinload(Order.payments))
            .where(Order.id == order_id)
        )
        return self.db.scalar(stmt)

    def get_by_external_order_id(self, external_order_id: str) -> Order | None:
        stmt = (
            select(Order)
            .options(selectinload(Order.items), selectinload(Order.payments))
            .where(Order.external_order_id == external_order_id)
        )
        return self.db.scalar(stmt)

    def create_or_update(
        self,
        *,
        external_order_id: str,
        source_version: int,
        status: str,
        channel: str | None,
        warehouse_code: str | None,
        comment: str | None,
        customer_id: int | None,
        items: list[dict],
        payments: list[dict],
    ) -> Order:
        order = self.get_by_external_order_id(external_order_id)
        if order is None:
            order = Order(external_order_id=external_order_id)
            self.db.add(order)
            self.db.flush()
        elif source_version < order.source_version:
            raise ValueError("Incoming order version is older than current order version")

        order.source_version = source_version
        order.status = status
        order.channel = channel
        order.warehouse_code = warehouse_code
        order.comment = comment
        order.customer_id = customer_id
        order.items.clear()
        order.payments.clear()

        total = Decimal("0.00")
        for item in items:
            row_total = Decimal(item["price"]) * item["quantity"] - Decimal(item["discount"])
            total += row_total
            order.items.append(OrderItem(**item))

        for payment in payments:
            order.payments.append(Payment(**payment))

        order.total_amount = total
        self.db.flush()
        return order
