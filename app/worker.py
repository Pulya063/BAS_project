import time

from app.core.config import get_settings
from app.core.db import SessionLocal
from app.workers.queue_worker import QueueWorker


def main() -> None:
    settings = get_settings()
    while True:
        with SessionLocal() as db:
            processed = QueueWorker(db).run_once()
        if not processed:
            time.sleep(settings.worker_poll_interval_seconds)


if __name__ == "__main__":
    main()
