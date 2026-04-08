from sqlalchemy.orm import Session

from app.repositories.integration_repository import OutboxRepository


class CRMExportService:
    def __init__(self, db: Session) -> None:
        self.repository = OutboxRepository(db)

    def enqueue_order_status(self, *, order_id: int, status: str) -> None:
        self.repository.create(
            event_type="order.status.changed",
            aggregate_type="order",
            aggregate_id=str(order_id),
            payload={"order_id": order_id, "status": status},
        )
