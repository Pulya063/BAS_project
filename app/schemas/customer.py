from pydantic import BaseModel, ConfigDict, EmailStr


class CustomerRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    external_id: str | None
    full_name: str
    phone: str | None
    email: EmailStr | None
