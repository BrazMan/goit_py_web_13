from pydantic import BaseModel, EmailStr, Field, ConfigDict
from datetime import date


class ContactSchema(BaseModel):
    first_name: str = Field(min_length=3, max_length=50)
    last_name: str = Field(min_length=3, max_length=75)
    email: EmailStr
    phone: str = Field(max_length=20)
    birthday: date = Field()
    description: str | None = None

class ContactUpdateSchema(BaseModel):
    first_name: str | None = Field(None, min_length=3, max_length=50)
    last_name: str | None = Field(None, min_length=3, max_length=75)
    email: EmailStr | None = None
    phone: str | None = Field(None, max_length=20)
    birthday: date | None = None
    description: str | None = None

class ContactResponse(BaseModel):
    id: int
    first_name: str
    last_name: str
    email: EmailStr
    phone: str
    birthday: date
    description: str | None = None

    model_config = ConfigDict(from_attributes=True)
