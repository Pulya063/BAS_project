from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.reservation import StockBalance, StockReservation, Warehouse


class WarehouseRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_or_create(self, code: str) -> Warehouse:
        warehouse = self.db.scalar(select(Warehouse).where(Warehouse.code == code))
        if warehouse is None:
            warehouse = Warehouse(code=code, name=code)
            self.db.add(warehouse)
            self.db.flush()
        return warehouse


class StockBalanceRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_or_create(self, warehouse_code: str, sku: str) -> StockBalance:
        stmt = select(StockBalance).where(
            StockBalance.warehouse_code == warehouse_code,
            StockBalance.sku == sku,
        )
        balance = self.db.scalar(stmt)
        if balance is None:
            balance = StockBalance(
                warehouse_code=warehouse_code,
                sku=sku,
                physical_qty=Decimal("0.00"),
                reserved_qty=Decimal("0.00"),
                pending_writeoff_qty=Decimal("0.00"),
            )
            self.db.add(balance)
            self.db.flush()
        return balance


class ReservationRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def upsert(self, *, order_id: int, warehouse_code: str, sku: str, quantity: Decimal) -> StockReservation:
        stmt = select(StockReservation).where(
            StockReservation.order_id == order_id,
            StockReservation.sku == sku,
        )
        reservation = self.db.scalar(stmt)
        if reservation is None:
            reservation = StockReservation(order_id=order_id, warehouse_code=warehouse_code, sku=sku, quantity=quantity)
            self.db.add(reservation)
        else:
            reservation.warehouse_code = warehouse_code
            reservation.quantity = quantity
        self.db.flush()
        return reservation
