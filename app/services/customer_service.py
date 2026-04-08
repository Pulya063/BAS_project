from sqlalchemy.orm import Session

from app.repositories.customer_repository import CustomerRepository
from app.schemas.crm import CRMCustomerPayload


class CustomerService:
    def __init__(self, db: Session) -> None:
        self.repository = CustomerRepository(db)

    def get_or_create_from_crm(self, payload: CRMCustomerPayload):
        if payload.external_id:
            customer = self.repository.get_by_external_id(payload.external_id)
            if customer is not None:
                return customer

        if payload.phone:
            customer = self.repository.get_by_phone(payload.phone)
            if customer is not None:
                return customer

        if payload.email:
            customer = self.repository.get_by_email(str(payload.email))
            if customer is not None:
                return customer

        return self.repository.create(
            full_name=payload.full_name,
            external_id=payload.external_id,
            phone=payload.phone,
            email=str(payload.email) if payload.email else None,
        )
