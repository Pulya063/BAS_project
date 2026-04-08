from sqlalchemy.orm import Session

from app.repositories.integration_repository import (
    AuditLogRepository,
    IntegrationQueueRepository,
    ManualReviewRepository,
    OutboxRepository,
    ProcessedMessageRepository,
)
from app.schemas.crm import CRMOrderPayload
from app.services.customer_service import CustomerService
from app.services.order_service import OrderService
from app.services.reservation_service import ReservationService


class CRMImportService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.processed_repo = ProcessedMessageRepository(db)
        self.queue_repo = IntegrationQueueRepository(db)
        self.audit_repo = AuditLogRepository(db)
        self.manual_review_repo = ManualReviewRepository(db)
        self.outbox_repo = OutboxRepository(db)

    def receive_order(self, payload: CRMOrderPayload):
        existing = self.processed_repo.get_by_message_id(payload.message_id)
        if existing is not None:
            raise ValueError("Message already processed")

        queue_item = self.queue_repo.create_incoming(
            entity_type="order",
            entity_external_id=payload.external_order_id,
            payload=payload.model_dump(mode="json"),
        )
        self.audit_repo.create(
            event_type="crm_order_received",
            level="info",
            message="CRM order received and queued",
            payload={"external_order_id": payload.external_order_id},
        )
        self.db.commit()
        return queue_item

    def process_queue_item(self, queue_item) -> None:
        payload = CRMOrderPayload.model_validate(queue_item.payload)

        if self.processed_repo.get_by_message_id(payload.message_id):
            queue_item.status = "done"
            self.queue_repo.save(queue_item)
            self.db.commit()
            return

        try:
            customer = CustomerService(self.db).get_or_create_from_crm(payload.customer)
            order = OrderService(self.db).create_or_update_from_crm(payload=payload, customer_id=customer.id)
            ReservationService(self.db).reserve_order_items(
                order_id=order.id,
                warehouse_code=payload.warehouse_code,
                items=[{"sku": item.sku, "quantity": item.qty} for item in payload.items],
            )
            self.processed_repo.create(
                message_id=payload.message_id,
                entity_type="order",
                entity_external_id=payload.external_order_id,
                source_version=payload.version,
            )
            self.outbox_repo.create(
                event_type="order.imported",
                aggregate_type="order",
                aggregate_id=str(order.id),
                payload={"order_id": order.id, "external_order_id": order.external_order_id},
            )
            self.audit_repo.create(
                event_type="crm_order_processed",
                level="info",
                message="CRM order processed",
                payload={"order_id": order.id, "external_order_id": order.external_order_id},
            )
            queue_item.status = "done"
            queue_item.last_error = None
            self.queue_repo.create_attempt(queue_id=queue_item.id, status="done")
            self.queue_repo.save(queue_item)
            self.db.commit()
        except ValueError as exc:
            queue_item.retry_count += 1
            queue_item.status = "manual"
            queue_item.last_error = str(exc)
            self.queue_repo.create_attempt(queue_id=queue_item.id, status="manual", error_message=str(exc))
            self.manual_review_repo.create(
                entity_type="order",
                entity_id=payload.external_order_id,
                reason=str(exc),
                payload=payload.model_dump(mode="json"),
            )
            self.audit_repo.create(
                event_type="crm_order_manual_review",
                level="warning",
                message=str(exc),
                payload={"external_order_id": payload.external_order_id},
            )
            self.queue_repo.save(queue_item)
            self.db.commit()
        except Exception as exc:  # noqa: BLE001
            queue_item.retry_count += 1
            queue_item.status = "retry"
            queue_item.last_error = str(exc)
            self.queue_repo.create_attempt(queue_id=queue_item.id, status="retry", error_message=str(exc))
            self.audit_repo.create(
                event_type="crm_order_retry",
                level="error",
                message=str(exc),
                payload={"external_order_id": payload.external_order_id},
            )
            self.queue_repo.save(queue_item)
            self.db.commit()
