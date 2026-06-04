from pydantic import BaseModel, EmailStr


class RequestEmail(BaseModel):
    email: EmailStr

class RequestPasswordResetSchema(BaseModel):
    email: EmailStr