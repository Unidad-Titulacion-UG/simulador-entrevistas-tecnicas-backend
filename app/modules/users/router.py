from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.i18n import get_locale
from app.db.database import get_db
from app.modules.auth.dependencies import require_role
from app.modules.users import service
from app.modules.users.schemas import (
    UserActionResponse,
    UserCreate,
    UserMessageResponse,
    UserResponse,
    UserStatusUpdate,
    UserUpdate,
)

router = APIRouter(prefix="/users", tags=["Users"])


@router.post("", response_model=UserMessageResponse, status_code=status.HTTP_201_CREATED)
def register_user(
    user_data: UserCreate,
    db: Session = Depends(get_db),
    locale: str = Depends(get_locale),
):
    user, message, email_sent, email_message = service.create_user(db, user_data)
    return UserMessageResponse(
        message=message.text(locale),
        code=message.code,
        email_sent=email_sent,
        email_message=email_message.text(locale),
        email_code=email_message.code,
        user=UserResponse.model_validate(user),
    )


@router.get("", response_model=list[UserResponse], dependencies=[Depends(require_role("admin"))])
def list_users(include_deleted: bool = Query(default=False), db: Session = Depends(get_db)):
    return service.get_users(db, include_deleted=include_deleted)


@router.get(
    "/{user_id}",
    response_model=UserResponse,
    dependencies=[Depends(require_role("admin"))],
)
def get_user(user_id: int, include_deleted: bool = Query(default=False), db: Session = Depends(get_db)):
    return service.get_user(db, user_id, include_deleted=include_deleted)


@router.patch(
    "/{user_id}",
    response_model=UserResponse,
)
def update_user(
    user_id: int,
    user_data: UserUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(require_role("admin")),
):
    return service.update_user(db, user_id, user_data, current_user.id)


@router.patch(
    "/{user_id}/status",
    response_model=UserResponse,
)
def update_user_status(
    user_id: int,
    status_data: UserStatusUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(require_role("admin")),
):
    return service.update_user_status(db, user_id, status_data.is_active, current_user.id)


@router.delete("/{user_id}", response_model=UserActionResponse)
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    locale: str = Depends(get_locale),
    current_user=Depends(require_role("admin")),
):
    user, message = service.delete_user(db, user_id, current_user.id)
    return UserActionResponse(message=message.text(locale), code=message.code, user=UserResponse.model_validate(user))


@router.post("/{user_id}/restore", response_model=UserActionResponse)
def restore_user(
    user_id: int,
    db: Session = Depends(get_db),
    locale: str = Depends(get_locale),
    _current_user=Depends(require_role("admin")),
):
    user, message = service.restore_user(db, user_id)
    return UserActionResponse(message=message.text(locale), code=message.code, user=UserResponse.model_validate(user))
