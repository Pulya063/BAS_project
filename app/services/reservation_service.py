from decimal import Decimal

from sqlalchemy.orm import Session

from app.repositories.stock_repository import ReservationRepository, StockBalanceRepository, WarehouseRepository


class ReservationService:
    def __init__(self, db: Session) -> None:
        self.warehouse_repository = WarehouseRepository(db)
        self.balance_repository = StockBalanceRepository(db)
        self.reservation_repository = ReservationRepository(db)

    def reserve_order_items(self, *, order_id: int, warehouse_code: str | None, items: list[dict]) -> None:
        if not warehouse_code:
            raise ValueError("Warehouse code is required for reservation")

        self.warehouse_repository.get_or_create(warehouse_code)

        for item in items:
            quantity = Decimal(item["quantity"])
            balance = self.balance_repository.get_or_create(warehouse_code, item["sku"])
            available = balance.physical_qty - balance.reserved_qty - balance.pending_writeoff_qty
            if available < quantity:
                raise ValueError(f"Insufficient stock for SKU {item['sku']} in warehouse {warehouse_code}")

            balance.reserved_qty += quantity
            self.reservation_repository.upsert(
                order_id=order_id,
                warehouse_code=warehouse_code,
                sku=item["sku"],
                quantity=quantity,
            )
