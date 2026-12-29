from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.i18n import get_locale
from app.db.database import get_db
from app.modules.auth.dependencies import require_role
from app.modules.users import service
from app.modules.users.schemas import (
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
def list_users(db: Session = Depends(get_db)):
    return service.get_users(db)


@router.get(
    "/{user_id}",
    response_model=UserResponse,
    dependencies=[Depends(require_role("admin"))],
)
def get_user(user_id: int, db: Session = Depends(get_db)):
    return service.get_user(db, user_id)


@router.patch(
    "/{user_id}",
    response_model=UserResponse,
    dependencies=[Depends(require_role("admin"))],
)
def update_user(user_id: int, user_data: UserUpdate, db: Session = Depends(get_db)):
    return service.update_user(db, user_id, user_data)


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
