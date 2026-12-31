from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.questions.models import Question


def get_question_by_id(db: Session, question_id: int, include_deleted: bool = False) -> Question | None:
    statement = select(Question).where(Question.id == question_id)
    if not include_deleted:
        statement = statement.where(Question.deleted_at.is_(None))
    return db.scalar(statement)


def get_questions(
    db: Session,
    *,
    status: str | None = None,
    area: str | None = None,
    difficulty: str | None = None,
    question_type: str | None = None,
    search: str | None = None,
    include_deleted: bool = False,
    order_by: str = "created_at",
    order_dir: str = "desc",
) -> list[Question]:
    statement = select(Question)
    if include_deleted:
        statement = statement.where(Question.deleted_at.is_not(None))
    else:
        statement = statement.where(Question.deleted_at.is_(None))
    if status:
        statement = statement.where(Question.status == status)
    if area:
        statement = statement.where(Question.area == area)
    if difficulty:
        statement = statement.where(Question.difficulty == difficulty)
    if question_type:
        statement = statement.where(Question.question_type == question_type)
    if search:
        term = f"%{search.strip()}%"
        statement = statement.where(Question.title.ilike(term) | Question.statement.ilike(term))

    order_map = {
        "created_at": Question.created_at,
        "updated_at": Question.updated_at,
        "title": Question.title,
        "area": Question.area,
        "difficulty": Question.difficulty,
        "question_type": Question.question_type,
        "total_score": Question.total_score,
    }
    if order_by not in order_map:
        order_by = "created_at"
    if order_dir not in {"asc", "desc"}:
        order_dir = "desc"
    column = order_map[order_by]
    statement = statement.order_by(column.desc() if order_dir == "desc" else column.asc(), Question.id.desc())
    return list(db.scalars(statement).all())


def create_question(db: Session, data: dict) -> Question:
    question = Question(**data, status="draft")
    db.add(question)
    db.flush()
    db.refresh(question)
    return question


def save_question(db: Session, question: Question) -> Question:
    db.flush()
    db.refresh(question)
    return question


def soft_delete_question(db: Session, question: Question) -> None:
    question.deleted_at = datetime.now(UTC)
    db.flush()
