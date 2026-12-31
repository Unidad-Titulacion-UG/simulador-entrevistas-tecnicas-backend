from datetime import UTC, datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.modules.users.models import User


def get_user_by_id(
    db: Session,
    user_id: int,
    include_deleted: bool = False,
    include_inactive: bool = False,
) -> User | None:
    statement = select(User).where(User.id == user_id)
    if not include_deleted:
        statement = statement.where(User.deleted_at.is_(None))
    if not include_inactive:
        statement = statement.where(User.is_active.is_(True))
    return db.scalar(statement)


def get_user_by_username(
    db: Session,
    username: str,
    include_deleted: bool = False,
    include_inactive: bool = False,
) -> User | None:
    statement = select(User).where(User.username == username)
    if not include_deleted:
        statement = statement.where(User.deleted_at.is_(None))
    if not include_inactive:
        statement = statement.where(User.is_active.is_(True))
    return db.scalar(statement)


def get_user_by_email(
    db: Session,
    email: str,
    include_deleted: bool = False,
    include_inactive: bool = False,
) -> User | None:
    statement = select(User).where(User.email == email)
    if not include_deleted:
        statement = statement.where(User.deleted_at.is_(None))
    if not include_inactive:
        statement = statement.where(User.is_active.is_(True))
    return db.scalar(statement)


def get_users(db: Session, include_deleted: bool = False) -> list[User]:
    statement = select(User)
    if include_deleted:
        statement = statement.where(User.deleted_at.is_not(None))
    else:
        statement = statement.where(User.deleted_at.is_(None))
    return list(db.scalars(statement.order_by(User.id)).all())


def count_active_admins(db: Session) -> int:
    statement = select(func.count()).select_from(User).where(
        User.role == "admin",
        User.is_active.is_(True),
        User.deleted_at.is_(None),
    )
    return int(db.scalar(statement) or 0)


def create_user(db: Session, user_data: dict) -> User:
    user = User(**user_data)
    db.add(user)
    db.flush()
    db.refresh(user)
    return user


def update_user(db: Session, user: User, user_data: dict) -> User:
    for field, value in user_data.items():
        setattr(user, field, value)
    db.flush()
    db.refresh(user)
    return user


def soft_delete_user(db: Session, user: User) -> None:
    user.deleted_at = datetime.now(UTC)
    db.flush()


def restore_user(db: Session, user: User) -> None:
    user.deleted_at = None
    db.flush()
