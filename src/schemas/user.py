from pydantic import BaseModel, EmailStr, Field, ConfigDict
from datetime import date

class UserSchema(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(min_length=8, max_length=50)

class UserResponse(BaseModel):
    id: int
    username: str = Field(min_length=3, max_length=50)
    email: EmailStr
    avatar: str | None

    model_config = ConfigDict(from_attributes=True)

class TokenSchema(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = 'bearer'


class ResetPasswordSchema(BaseModel):
    token: str
    new_password: str = Field(min_length=8)