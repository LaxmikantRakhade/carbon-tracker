from pydantic import BaseModel, EmailStr, Field

from app.models.user import UserRole
from app.schemas.user import UserRead


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class AuthResponse(Token):
    user: UserRead


class TokenPayload(BaseModel):
    sub: str
    role: UserRole


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=6)
    full_name: str = Field(..., min_length=1, max_length=255)
    role: UserRole = UserRole.CUSTOMER
    phone_number: str | None = Field(default=None, max_length=32)


class SocialLoginRequest(BaseModel):
    provider: str = Field(..., description="google or github")
    email: EmailStr
    full_name: str = Field(..., min_length=1, max_length=255)
    avatar_url: str | None = None
    social_id: str | None = None
    role: UserRole = UserRole.CUSTOMER

