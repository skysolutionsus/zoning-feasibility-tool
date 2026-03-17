from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from app.services.auth_service import verify_password, hash_password, create_token
from app.config import settings

router = APIRouter()


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


@router.post("/login", response_model=TokenResponse)
async def login(body: LoginRequest):
    if body.username != settings.APP_USERNAME:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    # Support both plaintext (dev) and bcrypt-hashed passwords
    password_ok = (
        body.password == settings.APP_PASSWORD
        if not settings.APP_PASSWORD.startswith("$2b$")
        else verify_password(body.password, settings.APP_PASSWORD)
    )
    if not password_ok:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    token = create_token(body.username)
    return TokenResponse(access_token=token)
