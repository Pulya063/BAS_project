from decimal import Decimal

from sqlalchemy import ForeignKey, Numeric, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base
from app.models.mixins import TimestampMixin


class Warehouse(TimestampMixin, Base):
    __tablename__ = "warehouses"

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(255))


class StockBalance(TimestampMixin, Base):
    __tablename__ = "stock_balances"
    __table_args__ = (UniqueConstraint("warehouse_code", "sku", name="uq_stock_balance_warehouse_sku"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    warehouse_code: Mapped[str] = mapped_column(String(64), index=True)
    sku: Mapped[str] = mapped_column(String(128), index=True)
    physical_qty: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    reserved_qty: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    pending_writeoff_qty: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)


class StockReservation(TimestampMixin, Base):
    __tablename__ = "stock_reservations"
    __table_args__ = (UniqueConstraint("order_id", "sku", name="uq_stock_reservation_order_sku"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id", ondelete="CASCADE"), index=True)
    warehouse_code: Mapped[str] = mapped_column(String(64), index=True)
    sku: Mapped[str] = mapped_column(String(128), index=True)
    quantity: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
