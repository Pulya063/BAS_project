from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.integration import (
    AuditLog,
    IntegrationAttempt,
    IntegrationQueue,
    ManualReviewCase,
    OutboxEvent,
    ProcessedMessage,
)


class ProcessedMessageRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_message_id(self, message_id: str) -> ProcessedMessage | None:
        return self.db.scalar(select(ProcessedMessage).where(ProcessedMessage.message_id == message_id))

    def create(
        self,
        *,
        message_id: str,
        entity_type: str,
        entity_external_id: str | None,
        source_version: int | None,
    ) -> ProcessedMessage:
        message = ProcessedMessage(
            message_id=message_id,
            entity_type=entity_type,
            entity_external_id=entity_external_id,
            source_version=source_version,
        )
        self.db.add(message)
        self.db.flush()
        return message


class IntegrationQueueRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create_incoming(self, *, entity_type: str, entity_external_id: str | None, payload: dict) -> IntegrationQueue:
        item = IntegrationQueue(
            direction="in",
            entity_type=entity_type,
            entity_external_id=entity_external_id,
            payload=payload,
            status="new",
        )
        self.db.add(item)
        self.db.flush()
        return item

    def fetch_next_new(self) -> IntegrationQueue | None:
        stmt = (
            select(IntegrationQueue)
            .where(IntegrationQueue.direction == "in", IntegrationQueue.status.in_(["new", "retry"]))
            .order_by(IntegrationQueue.created_at.asc())
            .limit(1)
        )
        return self.db.scalar(stmt)

    def create_attempt(self, *, queue_id: int, status: str, error_message: str | None = None) -> IntegrationAttempt:
        attempt = IntegrationAttempt(queue_id=queue_id, status=status, error_message=error_message)
        self.db.add(attempt)
        self.db.flush()
        return attempt

    def save(self, item: IntegrationQueue) -> IntegrationQueue:
        self.db.add(item)
        self.db.flush()
        return item


class OutboxRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, *, event_type: str, aggregate_type: str, aggregate_id: str, payload: dict) -> OutboxEvent:
        event = OutboxEvent(
            event_type=event_type,
            aggregate_type=aggregate_type,
            aggregate_id=aggregate_id,
            payload=payload,
        )
        self.db.add(event)
        self.db.flush()
        return event


class ManualReviewRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, *, entity_type: str, entity_id: str | None, reason: str, payload: dict | None) -> ManualReviewCase:
        case = ManualReviewCase(entity_type=entity_type, entity_id=entity_id, reason=reason, payload=payload)
        self.db.add(case)
        self.db.flush()
        return case


class AuditLogRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, *, event_type: str, level: str, message: str, payload: dict | None = None) -> AuditLog:
        event = AuditLog(event_type=event_type, level=level, message=message, payload=payload)
        self.db.add(event)
        self.db.flush()
        return event
