from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.interviews.models import Interview


def get_interview_by_id(db: Session, interview_id: int) -> Interview | None:
    statement = select(Interview).where(
        Interview.id == interview_id,
        Interview.deleted_at.is_(None),
    )
    return db.scalar(statement)


def get_interviews(db: Session) -> list[Interview]:
    statement = (
        select(Interview)
        .where(Interview.deleted_at.is_(None))
        .order_by(Interview.id)
    )
    return list(db.scalars(statement).all())


def create_interview(db: Session, interview_data: dict) -> Interview:
    interview = Interview(**interview_data)
    db.add(interview)
    db.flush()
    db.refresh(interview)
    return interview


def update_interview(db: Session, interview: Interview, interview_data: dict) -> Interview:
    for field, value in interview_data.items():
        setattr(interview, field, value)

    db.flush()
    db.refresh(interview)
    return interview


def soft_delete_interview(db: Session, interview: Interview) -> None:
    interview.deleted_at = datetime.now(UTC)
    db.flush()
