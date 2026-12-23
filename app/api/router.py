from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.modules.auth.router import router as auth_router
from app.modules.interviews.router import router as interviews_router
from app.modules.users.router import router as users_router

router = APIRouter()

@router.get("/health", tags=["Health"])
def health_check(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))

    return {
        "status": "ok",
        "database": "connected",
    }

router.include_router(users_router)
router.include_router(auth_router)
router.include_router(interviews_router)
