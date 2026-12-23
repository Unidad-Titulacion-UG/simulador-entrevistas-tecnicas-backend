from sqlalchemy.orm import Session

from app.modules.interviews import repository
from app.modules.interviews.models import Interview
from app.modules.interviews.schemas import InterviewCreate, InterviewUpdate


def get_interview(db: Session, interview_id: int) -> Interview:
    interview = repository.get_interview_by_id(db, interview_id)

    if not interview:
        raise ValueError("Entrevista no encontrada")

    return interview


def get_interviews(db: Session) -> list[Interview]:
    return repository.get_interviews(db)


def create_interview(db: Session, interview_data: InterviewCreate) -> Interview:
    interview = repository.create_interview(db, interview_data.model_dump())
    db.commit()
    db.refresh(interview)
    return interview


def update_interview(
    db: Session,
    interview_id: int,
    interview_data: InterviewUpdate,
) -> Interview:
    interview = get_interview(db, interview_id)
    changes = interview_data.model_dump(exclude_unset=True)

    updated_interview = repository.update_interview(db, interview, changes)
    db.commit()
    db.refresh(updated_interview)
    return updated_interview


def delete_interview(db: Session, interview_id: int) -> None:
    interview = get_interview(db, interview_id)
    repository.soft_delete_interview(db, interview)
    db.commit()
