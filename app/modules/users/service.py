from sqlalchemy.orm import Session

from app.core.email import send_verification_email
from app.core.messages import (
    AppError,
    USER_CREATED,
    USER_EMAIL_EXISTS,
    USER_NOT_FOUND,
    USER_USERNAME_EXISTS,
    USER_VERIFICATION_EMAIL_FAILED,
    USER_VERIFICATION_EMAIL_SENT,
)
from app.core.security import (
    create_email_verification_token,
    hash_email_verification_token,
    hash_password,
)
from app.modules.users import repository
from app.modules.users.models import User
from app.modules.users.schemas import UserCreate, UserUpdate


def create_user(db: Session, user_data: UserCreate):
    if repository.get_user_by_username(db, user_data.username):
        raise AppError(USER_USERNAME_EXISTS)

    if repository.get_user_by_email(db, user_data.email):
        raise AppError(USER_EMAIL_EXISTS)

    user = repository.create_user(
        db,
        {
            **user_data.model_dump(exclude={"password"}),
            "password_hash": hash_password(user_data.password),
        },
    )

    token = create_email_verification_token(user.id)
    user.email_verification_token_hash = hash_email_verification_token(token)
    db.commit()
    db.refresh(user)

    email_sent = send_verification_email(user.name, user.email, token)
    email_message = USER_VERIFICATION_EMAIL_SENT if email_sent else USER_VERIFICATION_EMAIL_FAILED
    return user, USER_CREATED, email_sent, email_message


def get_user(db: Session, user_id: int) -> User:
    user = repository.get_user_by_id(db, user_id)
    if not user:
        raise AppError(USER_NOT_FOUND)
    return user


def get_users(db: Session) -> list[User]:
    return repository.get_users(db)


def update_user(db: Session, user_id: int, user_data: UserUpdate) -> User:
    user = get_user(db, user_id)
    changes = user_data.model_dump(exclude_unset=True)

    if "username" in changes:
        existing_user = repository.get_user_by_username(db, changes["username"])
        if existing_user and existing_user.id != user.id:
            raise AppError(USER_USERNAME_EXISTS)

    updated_user = repository.update_user(db, user, changes)
    db.commit()
    db.refresh(updated_user)
    return updated_user


def delete_user(db: Session, user_id: int) -> None:
    user = get_user(db, user_id)
    repository.soft_delete_user(db, user)
    db.commit()
