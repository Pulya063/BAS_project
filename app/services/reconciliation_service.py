from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.integration import IntegrationQueue
from app.models.reservation import StockBalance, StockReservation


class ReconciliationService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def find_stuck_queue_items(self) -> list[IntegrationQueue]:
        stmt = select(IntegrationQueue).where(IntegrationQueue.status == "processing")
        return list(self.db.scalars(stmt).all())

    def find_orphan_reservations(self) -> list[StockReservation]:
        stmt = select(StockReservation)
        return list(self.db.scalars(stmt).all())

    def find_negative_available_balances(self) -> list[StockBalance]:
        stmt = select(StockBalance)
        balances = list(self.db.scalars(stmt).all())
        return [b for b in balances if (b.physical_qty - b.reserved_qty - b.pending_writeoff_qty) < 0]
