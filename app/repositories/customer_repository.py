from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.customer import Customer


class CustomerRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_external_id(self, external_id: str) -> Customer | None:
        return self.db.scalar(select(Customer).where(Customer.external_id == external_id))

    def get_by_phone(self, phone: str) -> Customer | None:
        return self.db.scalar(select(Customer).where(Customer.phone == phone))

    def get_by_email(self, email: str) -> Customer | None:
        return self.db.scalar(select(Customer).where(Customer.email == email))

    def create(self, *, full_name: str, external_id: str | None, phone: str | None, email: str | None) -> Customer:
        customer = Customer(full_name=full_name, external_id=external_id, phone=phone, email=email)
        self.db.add(customer)
        self.db.flush()
        return customer
