from sqlalchemy.orm import Session

from app.repositories.integration_repository import IntegrationQueueRepository
from app.services.crm_import_service import CRMImportService


class QueueWorker:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.queue_repository = IntegrationQueueRepository(db)
        self.import_service = CRMImportService(db)

    def run_once(self) -> bool:
        item = self.queue_repository.fetch_next_new()
        if item is None:
            return False

        item.status = "processing"
        self.queue_repository.save(item)
        self.db.commit()
        self.import_service.process_queue_item(item)
        return True
