from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.crm import CRMOrderPayload
from app.services.crm_import_service import CRMImportService

router = APIRouter()


@router.post("/orders", status_code=status.HTTP_202_ACCEPTED)
def receive_order_webhook(
    payload: CRMOrderPayload,
    db: Session = Depends(get_db),
) -> dict[str, str]:
    service = CRMImportService(db)
    try:
        message = service.receive_order(payload)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc

    return {"status": "accepted", "message_id": str(message.id)}
