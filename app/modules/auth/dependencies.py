from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.messages import (
    AppError,
    AUTH_FORBIDDEN,
    AUTH_TOKEN_INVALID,
    AUTH_USER_NOT_FOUND,
)
from app.core.security import get_current_user_id
from app.db.database import get_db
from app.modules.users import repository

bearer_scheme = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db),
):
    try:
        user_id = get_current_user_id(credentials.credentials)
    except Exception as error:
        raise AppError(AUTH_TOKEN_INVALID) from error

    user = repository.get_user_by_id(db, user_id)
    if not user:
        raise AppError(AUTH_USER_NOT_FOUND)

    return user


def require_role(*allowed_roles: str):
    def role_checker(current_user=Depends(get_current_user)):
        if current_user.role not in allowed_roles:
            raise AppError(AUTH_FORBIDDEN)
        return current_user

    return role_checker
