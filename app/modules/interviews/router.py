from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.modules.auth.dependencies import require_role
from app.modules.interviews import service
from app.modules.interviews.schemas import (
    InterviewCreate,
    InterviewResponse,
    InterviewUpdate,
)

router = APIRouter(prefix="/interviews", tags=["Interviews"])


def build_service_error(error: ValueError) -> HTTPException:
    detail = str(error)
    status_code = (
        status.HTTP_404_NOT_FOUND
        if "no encontrada" in detail
        else status.HTTP_409_CONFLICT
    )
    return HTTPException(status_code=status_code, detail=detail)


@router.get(
    "",
    response_model=list[InterviewResponse],
    dependencies=[Depends(require_role("admin"))],
)
def list_interviews(db: Session = Depends(get_db)):
    return service.get_interviews(db)


@router.post(
    "",
    response_model=InterviewResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_role("admin"))],
)
def create_interview(
    interview_data: InterviewCreate,
    db: Session = Depends(get_db),
):
    return service.create_interview(db, interview_data)


@router.get(
    "/{interview_id}",
    response_model=InterviewResponse,
    dependencies=[Depends(require_role("admin"))],
)
def get_interview(interview_id: int, db: Session = Depends(get_db)):
    try:
        return service.get_interview(db, interview_id)
    except ValueError as error:
        raise build_service_error(error) from error


@router.patch(
    "/{interview_id}",
    response_model=InterviewResponse,
    dependencies=[Depends(require_role("admin"))],
)
def update_interview(
    interview_id: int,
    interview_data: InterviewUpdate,
    db: Session = Depends(get_db),
):
    try:
        return service.update_interview(db, interview_id, interview_data)
    except ValueError as error:
        raise build_service_error(error) from error


@router.delete(
    "/{interview_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_role("admin"))],
)
def delete_interview(interview_id: int, db: Session = Depends(get_db)):
    try:
        service.delete_interview(db, interview_id)
    except ValueError as error:
        raise build_service_error(error) from error
