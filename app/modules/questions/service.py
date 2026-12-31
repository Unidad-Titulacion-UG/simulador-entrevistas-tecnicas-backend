import copy

from sqlalchemy.orm import Session

from app.core.messages import (
    AppError,
    QUESTION_CREATED,
    QUESTION_DEACTIVATED,
    QUESTION_DELETED,
    QUESTION_DUPLICATED,
    QUESTION_INVALID_CONFIGURATION,
    QUESTION_INVALID_STATUS,
    QUESTION_NOT_FOUND,
    QUESTION_NOT_PUBLISHABLE,
    QUESTION_PUBLISHED,
    QUESTION_RESTORED,
    QUESTION_UPDATED,
)
from app.modules.questions import repository
from app.modules.questions.models import Question

VALID_STATUSES = {"draft", "published", "inactive"}


def _non_empty_list(value, min_len: int) -> bool:
    return isinstance(value, list) and len(value) >= min_len


def _valid_text_list(value, min_len: int, max_len: int | None = None) -> bool:
    if not isinstance(value, list) or len(value) < min_len:
        return False
    if max_len is not None and len(value) > max_len:
        return False
    normalized = []
    for item in value:
        if not isinstance(item, str) or not item.strip():
            return False
        normalized.append(item.strip().casefold())
    return len(normalized) == len(set(normalized))


def _validate_configuration(question: Question) -> bool:
    config = question.configuration
    if not isinstance(config, dict):
        return False
    qtype = question.question_type
    total = question.total_score

    if qtype == "true_false":
        return isinstance(config.get("correct_answer"), bool)

    if qtype in {"single_choice", "code_prediction"}:
        options = config.get("options")
        correct = config.get("correct_option")
        option_texts = [o.get("text") if isinstance(o, dict) else None for o in options] if isinstance(options, list) else None
        if not _valid_text_list(option_texts, 2, 5):
            return False
        if not isinstance(correct, int) or isinstance(correct, bool) or not 0 <= correct < len(options):
            return False
        for index, option in enumerate(options):
            score = option.get("score")
            if not isinstance(score, int) or isinstance(score, bool) or score < 0:
                return False
            if score != (total if index == correct else 0):
                return False
        return True

    if qtype == "multiple_choice":
        options = config.get("options")
        correct = config.get("correct_options")
        if not isinstance(options, list) or not 2 <= len(options) <= 5:
            return False
        if not _valid_text_list([o.get("text") if isinstance(o, dict) else None for o in options], 2, 5):
            return False
        for option in options:
            score = option.get("score")
            if not isinstance(score, int) or isinstance(score, bool) or score < 0:
                return False
        if not isinstance(correct, list) or not 2 <= len(correct) <= len(options):
            return False
        if any(not isinstance(i, int) or isinstance(i, bool) or not 0 <= i < len(options) for i in correct):
            return False
        if len(set(correct)) != len(correct):
            return False
        return sum(options[i]["score"] for i in correct) == total

    if qtype == "fill_blanks":
        blanks = config.get("blanks")
        if not _non_empty_list(blanks, 1):
            return False
        for blank in blanks:
            if not isinstance(blank, dict):
                return False
            if not _valid_text_list(blank.get("options"), 2, 5):
                return False
            correct = blank.get("correct_option")
            if not isinstance(correct, int) or isinstance(correct, bool) or not 0 <= correct < len(blank["options"]):
                return False
        return True

    if qtype == "matching":
        pairs = config.get("pairs")
        if not _non_empty_list(pairs, 2):
            return False
        lefts, rights = [], []
        for pair in pairs:
            if not isinstance(pair, dict):
                return False
            left, right = pair.get("left"), pair.get("right")
            if not isinstance(left, str) or not left.strip() or not isinstance(right, str) or not right.strip():
                return False
            lefts.append(left.strip().casefold())
            rights.append(right.strip().casefold())
        return len(set(lefts)) == len(lefts) and len(set(rights)) == len(rights)

    if qtype == "ordering":
        return _valid_text_list(config.get("items"), 2)

    return False


def _validate_publishable(question: Question) -> None:
    if any(not str(value).strip() for value in [question.title, question.statement, question.explanation]):
        raise AppError(QUESTION_NOT_PUBLISHABLE)
    if question.time_limit_seconds <= 0 or question.total_score < 0:
        raise AppError(QUESTION_NOT_PUBLISHABLE)
    if not _validate_configuration(question):
        raise AppError(QUESTION_INVALID_CONFIGURATION)


def get_question(db: Session, question_id: int, include_deleted: bool = False) -> Question:
    question = repository.get_question_by_id(db, question_id, include_deleted=include_deleted)
    if not question:
        raise AppError(QUESTION_NOT_FOUND)
    return question


def list_questions(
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
    if status and status not in VALID_STATUSES:
        raise AppError(QUESTION_INVALID_STATUS)
    return repository.get_questions(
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


def create_question(db: Session, data: dict):
    question = repository.create_question(db, data)
    db.commit()
    db.refresh(question)
    return question, QUESTION_CREATED


def update_question(db: Session, question_id: int, data: dict):
    question = get_question(db, question_id)
    for field, value in data.items():
        setattr(question, field, value)
    if question.status == "published":
        _validate_publishable(question)
    repository.save_question(db, question)
    db.commit()
    db.refresh(question)
    return question, QUESTION_UPDATED


def duplicate_question(db: Session, question_id: int):
    question = get_question(db, question_id)
    title = f"{question.title} (copia)"
    duplicated = Question(
        title=title[:200],
        statement=question.statement,
        area=question.area,
        difficulty=question.difficulty,
        question_type=question.question_type,
        time_limit_seconds=question.time_limit_seconds,
        total_score=question.total_score,
        explanation=question.explanation,
        configuration=copy.deepcopy(question.configuration),
        status="draft",
    )
    db.add(duplicated)
    db.flush()
    db.commit()
    db.refresh(duplicated)
    return duplicated, QUESTION_DUPLICATED


def publish_question(db: Session, question_id: int):
    question = get_question(db, question_id)
    _validate_publishable(question)
    question.status = "published"
    repository.save_question(db, question)
    db.commit()
    db.refresh(question)
    return question, QUESTION_PUBLISHED



def deactivate_question(db: Session, question_id: int):
    question = get_question(db, question_id)
    question.status = "inactive"
    repository.save_question(db, question)
    db.commit()
    db.refresh(question)
    return question, QUESTION_DEACTIVATED


def delete_question(db: Session, question_id: int):
    question = get_question(db, question_id)
    repository.soft_delete_question(db, question)
    db.commit()
    return QUESTION_DELETED


def restore_question(db: Session, question_id: int):
    question = get_question(db, question_id, include_deleted=True)
    if question.deleted_at is None:
        return question, QUESTION_RESTORED
    question.deleted_at = None
    if question.status not in VALID_STATUSES:
        question.status = "draft"
    repository.save_question(db, question)
    db.commit()
    db.refresh(question)
    return question, QUESTION_RESTORED
