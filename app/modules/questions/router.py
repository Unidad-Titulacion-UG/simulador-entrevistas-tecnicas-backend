from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.i18n import get_locale
from app.db.database import get_db
from app.modules.auth.dependencies import require_role
from app.modules.questions import service
from app.modules.questions.schemas import (
    QuestionCreate,
    QuestionListItem,
    QuestionMessageResponse,
    QuestionResponse,
    QuestionUpdate,
)

router = APIRouter(prefix="/admin/questions", tags=["Questions"])


@router.get("", response_model=list[QuestionListItem], dependencies=[Depends(require_role("admin"))])
def list_questions(
    status: str | None = Query(default=None),
    area: str | None = Query(default=None),
    difficulty: str | None = Query(default=None),
    question_type: str | None = Query(default=None),
    search: str | None = Query(default=None),
    include_deleted: bool = Query(default=False),
    order_by: str = Query(default="created_at"),
    order_dir: str = Query(default="desc"),
    db: Session = Depends(get_db),
):
    return service.list_questions(
        db,
        status=status,
        area=area,
        difficulty=difficulty,
        question_type=question_type,
        search=search,
        include_deleted=include_deleted,
        order_by=order_by,
        order_dir=order_dir,
    )


@router.get("/{question_id}", response_model=QuestionResponse, dependencies=[Depends(require_role("admin"))])
def get_question(question_id: int, include_deleted: bool = Query(default=False), db: Session = Depends(get_db)):
    return service.get_question(db, question_id, include_deleted=include_deleted)


@router.post("", response_model=QuestionMessageResponse, status_code=status.HTTP_201_CREATED, dependencies=[Depends(require_role("admin"))])
def create_question(
    data: QuestionCreate,
    db: Session = Depends(get_db),
    locale: str = Depends(get_locale),
):
    question, message = service.create_question(db, data.model_dump())
    return QuestionMessageResponse(message=message.text(locale), code=message.code, question=question)


@router.patch("/{question_id}", response_model=QuestionMessageResponse, dependencies=[Depends(require_role("admin"))])
def update_question(
    question_id: int,
    data: QuestionUpdate,
    db: Session = Depends(get_db),
    locale: str = Depends(get_locale),
):
    question, message = service.update_question(db, question_id, data.model_dump(exclude_unset=True))
    return QuestionMessageResponse(message=message.text(locale), code=message.code, question=question)


@router.post("/{question_id}/duplicate", response_model=QuestionMessageResponse, status_code=status.HTTP_201_CREATED, dependencies=[Depends(require_role("admin"))])
def duplicate_question(question_id: int, db: Session = Depends(get_db), locale: str = Depends(get_locale)):
    question, message = service.duplicate_question(db, question_id)
    return QuestionMessageResponse(message=message.text(locale), code=message.code, question=question)


@router.post("/{question_id}/publish", response_model=QuestionMessageResponse, dependencies=[Depends(require_role("admin"))])
def publish_question(question_id: int, db: Session = Depends(get_db), locale: str = Depends(get_locale)):
    question, message = service.publish_question(db, question_id)
    return QuestionMessageResponse(message=message.text(locale), code=message.code, question=question)


@router.post("/{question_id}/deactivate", response_model=QuestionMessageResponse, dependencies=[Depends(require_role("admin"))])
def deactivate_question(question_id: int, db: Session = Depends(get_db), locale: str = Depends(get_locale)):
    question, message = service.deactivate_question(db, question_id)
    return QuestionMessageResponse(message=message.text(locale), code=message.code, question=question)


@router.delete("/{question_id}", response_model=QuestionMessageResponse, dependencies=[Depends(require_role("admin"))])
def delete_question(question_id: int, db: Session = Depends(get_db), locale: str = Depends(get_locale)):
    message = service.delete_question(db, question_id)
    question = service.get_question(db, question_id, include_deleted=True)
    return QuestionMessageResponse(message=message.text(locale), code=message.code, question=question)


@router.post("/{question_id}/restore", response_model=QuestionMessageResponse, dependencies=[Depends(require_role("admin"))])
def restore_question(question_id: int, db: Session = Depends(get_db), locale: str = Depends(get_locale)):
    question, message = service.restore_question(db, question_id)
    return QuestionMessageResponse(message=message.text(locale), code=message.code, question=question)
