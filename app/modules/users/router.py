from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.modules.auth.dependencies import require_role
from app.modules.users import service
from app.modules.users.schemas import UserCreate, UserResponse, UserUpdate

router = APIRouter(prefix="/users", tags=["Users"])


def build_service_error(error: ValueError) -> HTTPException:
    detail = str(error)
    status_code = (
        status.HTTP_404_NOT_FOUND
        if "no encontrado" in detail
        else status.HTTP_409_CONFLICT
    )
    return HTTPException(status_code=status_code, detail=detail)


@router.post(
    "",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
def register_user(
    user_data: UserCreate,
    db: Session = Depends(get_db),
):
    try:
        return service.create_user(db, user_data)
    except ValueError as error:
        raise build_service_error(error) from error


@router.get(
    "",
    response_model=list[UserResponse],
    dependencies=[Depends(require_role("admin"))],
)
def list_users(db: Session = Depends(get_db)):
    return service.get_users(db)


@router.get(
    "/{user_id}",
    response_model=UserResponse,
    dependencies=[Depends(require_role("admin"))],
)
def get_user(user_id: int, db: Session = Depends(get_db)):
    try:
        return service.get_user(db, user_id)
    except ValueError as error:
        raise build_service_error(error) from error


@router.patch(
    "/{user_id}",
    response_model=UserResponse,
    dependencies=[Depends(require_role("admin"))],
)
def update_user(
    user_id: int,
    user_data: UserUpdate,
    db: Session = Depends(get_db),
):
    try:
        return service.update_user(db, user_id, user_data)
    except ValueError as error:
        raise build_service_error(error) from error


@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_role("admin"))],
)
def delete_user(user_id: int, db: Session = Depends(get_db)):
    try:
        service.delete_user(db, user_id)
    except ValueError as error:
        raise build_service_error(error) from error
