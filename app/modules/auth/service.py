import hmac
from datetime import UTC, datetime

from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.email import create_email_html, send_email, send_verification_email
from app.core.messages import (
    AppError,
    AUTH_EMAIL_NOT_VERIFIED_RESEND_FAILED,
    AUTH_EMAIL_NOT_VERIFIED_RESENT,
    AUTH_INVALID_CREDENTIALS,
    EMAIL_ALREADY_VERIFIED,
    EMAIL_VERIFICATION_INVALID,
    PASSWORD_RESET_INVALID,
    PASSWORD_RESET_REQUESTED,
    PASSWORD_RESET_SUCCESS,
    USER_NOT_FOUND,
)
from app.core.security import (
    create_access_token,
    create_email_verification_token,
    create_password_reset_token,
    hash_email_verification_token,
    hash_reset_token,
    verify_email_verification_token,
    verify_password,
    verify_password_reset_token,
)
from app.modules.users import repository
from app.modules.users.models import User


def authenticate_user(db: Session, username: str, password: str) -> str:
    user = (
        repository.get_user_by_email(db, username)
        if "@" in username
        else repository.get_user_by_username(db, username)
    )

    if not user or not verify_password(password, user.password_hash):
        raise AppError(AUTH_INVALID_CREDENTIALS)

    if not user.is_email_verified:
        token = create_email_verification_token(user.id)
        user.email_verification_token_hash = hash_email_verification_token(token)
        db.commit()

        email_sent = send_verification_email(user.name, user.email, token)
        message = (
            AUTH_EMAIL_NOT_VERIFIED_RESENT
            if email_sent
            else AUTH_EMAIL_NOT_VERIFIED_RESEND_FAILED
        )
        raise AppError(message, {"email_sent": email_sent})

    user.last_login_at = datetime.now(UTC)
    db.commit()

    return create_access_token(str(user.id))


def verify_user_email(db: Session, token: str) -> None:
    try:
        user_id = verify_email_verification_token(token)
    except Exception as error:
        raise AppError(EMAIL_VERIFICATION_INVALID) from error

    user = repository.get_user_by_id(db, user_id)
    if not user or not user.email_verification_token_hash or not hmac.compare_digest(
        user.email_verification_token_hash,
        hash_email_verification_token(token),
    ):
        raise AppError(EMAIL_VERIFICATION_INVALID)

    if user.is_email_verified:
        raise AppError(EMAIL_ALREADY_VERIFIED)

    user.is_email_verified = True
    user.email_verification_token_hash = None
    db.commit()


def request_password_recovery(db: Session, email: str) -> None:
    user = repository.get_user_by_email(db, email)
    if not user or not user.is_email_verified:
        return

    token = create_password_reset_token(user.id)
    user.password_reset_token_hash = hash_reset_token(token)
    db.commit()

    recovery_url = f"{settings.FRONTEND_URL}/reset-password?token={token}"

    try:
        send_email(
            to_email=user.email,
            subject="Recuperación de contraseña",
            body=(
                f"Hola, {user.name}:\n\n"
                "Recibimos una solicitud para restablecer tu contraseña.\n\n"
                "Para establecer una nueva contraseña, ingresa al siguiente enlace:\n\n"
                f"{recovery_url}\n\n"
                "Este enlace expirará en 1 hora.\n\n"
                "Si no solicitaste este cambio, puedes ignorar este mensaje."
            ),
            html_body=create_email_html(
                title="Recuperación de contraseña",
                greeting=user.name,
                message=(
                    "Recibimos una solicitud para restablecer tu contraseña "
                    "de tu cuenta. Utiliza el siguiente botón para establecer "
                    "una nueva contraseña."
                ),
                button_text="Restablecer contraseña",
                button_url=recovery_url,
                expiration="Este enlace expirará en 1 hora.",
                notice=(
                    "Si no solicitaste este cambio, puedes ignorar "
                    "este mensaje. Tu contraseña actual permanecerá sin cambios."
                ),
            ),
        )
    except Exception:
        return


def get_valid_reset_user(db: Session, token: str) -> User:
    try:
        user_id = verify_password_reset_token(token)
    except Exception as error:
        raise AppError(PASSWORD_RESET_INVALID) from error

    user = repository.get_user_by_id(db, user_id)
    if not user or not user.password_reset_token_hash or not hmac.compare_digest(
        user.password_reset_token_hash, hash_reset_token(token)
    ):
        raise AppError(PASSWORD_RESET_INVALID)

    return user


def validate_reset_token(db: Session, token: str) -> None:
    get_valid_reset_user(db, token)


def reset_password(db: Session, token: str, new_password: str) -> None:
    user = get_valid_reset_user(db, token)

    from app.core.security import hash_password

    user.password_hash = hash_password(new_password)
    user.password_reset_token_hash = None
    db.commit()
