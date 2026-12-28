from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.i18n import get_locale
from app.core.messages import (
    EMAIL_VERIFIED,
    PASSWORD_RESET_REQUESTED,
    PASSWORD_RESET_SUCCESS,
)
from app.db.database import get_db
from app.modules.auth import service
from app.modules.auth.dependencies import get_current_user
from app.modules.auth.schemas import (
    EmailVerificationRequest,
    LoginRequest,
    PasswordRecoveryRequest,
    PasswordResetRequest,
    PasswordResetTokenRequest,
    TokenResponse,
)
from app.modules.users.models import User

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/login")
def login(credentials: LoginRequest, db: Session = Depends(get_db)):
    access_token = service.authenticate_user(
        db,
        credentials.username,
        credentials.password,
    )
    return TokenResponse(access_token=access_token)


@router.get("/me")
def get_authenticated_user(current_user: User = Depends(get_current_user)):
    return {
        "id": current_user.id,
        "name": current_user.name,
        "last_name": current_user.last_name,
        "username": current_user.username,
        "email": current_user.email,
        "role": current_user.role,
    }


@router.post("/verify-email")
def verify_email(
    verification_data: EmailVerificationRequest,
    db: Session = Depends(get_db),
    locale: str = Depends(get_locale),
):
    service.verify_user_email(db, verification_data.token)
    return {"message": EMAIL_VERIFIED.text(locale), "code": EMAIL_VERIFIED.code}


@router.post("/forgot-password")
def forgot_password(
    recovery_data: PasswordRecoveryRequest,
    db: Session = Depends(get_db),
    locale: str = Depends(get_locale),
):
    service.request_password_recovery(db, recovery_data.email)
    return {
        "message": PASSWORD_RESET_REQUESTED.text(locale),
        "code": PASSWORD_RESET_REQUESTED.code,
    }


@router.post("/verify-reset-token")
def verify_reset_token(
    reset_token: PasswordResetTokenRequest,
    db: Session = Depends(get_db),
):
    service.validate_reset_token(db, reset_token.token)
    return {"valid": True}


@router.post("/reset-password")
def reset_password(
    reset_data: PasswordResetRequest,
    db: Session = Depends(get_db),
    locale: str = Depends(get_locale),
):
    service.reset_password(db, reset_data.token, reset_data.new_password)
    return {
        "message": PASSWORD_RESET_SUCCESS.text(locale),
        "code": PASSWORD_RESET_SUCCESS.code,
    }
