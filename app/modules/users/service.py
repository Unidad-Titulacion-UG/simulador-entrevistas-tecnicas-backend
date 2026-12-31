from sqlalchemy.orm import Session

from app.core.email import send_verification_email
from app.core.messages import (
    AppError,
    USER_CANNOT_CHANGE_OWN_ROLE,
    USER_CANNOT_DELETE_SELF,
    USER_CANNOT_DISABLE_SELF,
    USER_CREATED,
    USER_DELETED,
    USER_EMAIL_EXISTS,
    USER_LAST_ACTIVE_ADMIN_REQUIRED,
    USER_NOT_FOUND,
    USER_RESTORED,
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
    if repository.get_user_by_username(db, user_data.username, include_deleted=True, include_inactive=True):
        raise AppError(USER_USERNAME_EXISTS)

    if repository.get_user_by_email(db, user_data.email, include_deleted=True, include_inactive=True):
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


def get_user(db: Session, user_id: int, include_deleted: bool = False) -> User:
    user = repository.get_user_by_id(db, user_id, include_deleted=include_deleted, include_inactive=True)
    if not user:
        raise AppError(USER_NOT_FOUND)
    return user


def get_users(db: Session, include_deleted: bool = False) -> list[User]:
    return repository.get_users(db, include_deleted=include_deleted)


def update_user(db: Session, user_id: int, user_data: UserUpdate, current_user_id: int) -> User:
    user = get_user(db, user_id)
    changes = user_data.model_dump(exclude_unset=True)

    if "username" in changes:
        existing_user = repository.get_user_by_username(db, changes["username"], include_deleted=True, include_inactive=True)
        if existing_user and existing_user.id != user.id:
            raise AppError(USER_USERNAME_EXISTS)

    if "role" in changes and user.id == current_user_id and changes["role"] != user.role:
        raise AppError(USER_CANNOT_CHANGE_OWN_ROLE)

    if "role" in changes and changes["role"] != "admin":
        _ensure_not_last_active_admin(db, user)

    updated_user = repository.update_user(db, user, changes)
    db.commit()
    db.refresh(updated_user)
    return updated_user


def _ensure_not_last_active_admin(db: Session, user: User) -> None:
    if user.role == "admin" and user.is_active and user.deleted_at is None and repository.count_active_admins(db) <= 1:
        raise AppError(USER_LAST_ACTIVE_ADMIN_REQUIRED)


def update_user_status(db: Session, user_id: int, is_active: bool, current_user_id: int) -> User:
    user = repository.get_user_by_id(db, user_id, include_deleted=False, include_inactive=True)
    if not user:
        raise AppError(USER_NOT_FOUND)
    if not is_active and user.id == current_user_id:
        raise AppError(USER_CANNOT_DISABLE_SELF)
    if not is_active:
        _ensure_not_last_active_admin(db, user)
    user.is_active = is_active
    db.flush()
    db.commit()
    db.refresh(user)
    return user


def delete_user(db: Session, user_id: int, current_user_id: int):
    user = repository.get_user_by_id(db, user_id, include_deleted=False, include_inactive=True)
    if not user:
        raise AppError(USER_NOT_FOUND)
    if user.id == current_user_id:
        raise AppError(USER_CANNOT_DELETE_SELF)
    _ensure_not_last_active_admin(db, user)
    repository.soft_delete_user(db, user)
    db.commit()
    db.refresh(user)
    return user, USER_DELETED


def restore_user(db: Session, user_id: int):
    user = repository.get_user_by_id(db, user_id, include_deleted=True, include_inactive=True)
    if not user:
        raise AppError(USER_NOT_FOUND)
    if user.deleted_at is None:
        return user, USER_RESTORED
    repository.restore_user(db, user)
    db.commit()
    db.refresh(user)
    return user, USER_RESTORED
