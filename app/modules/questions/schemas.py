from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

AREAS = {"fundamentos_desarrollo_web", "logica_programacion", "bases_de_datos"}
DIFFICULTIES = {"junior", "semi_senior", "senior"}
QUESTION_TYPES = {
    "true_false",
    "single_choice",
    "multiple_choice",
    "fill_blanks",
    "matching",
    "ordering",
    "code_prediction",
}


class QuestionBase(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    statement: str = Field(min_length=1)
    area: str
    difficulty: str
    question_type: str
    time_limit_seconds: int = Field(gt=0)
    total_score: int = Field(ge=0)
    explanation: str = Field(min_length=1)
    configuration: dict

    @field_validator("title", "statement", "explanation")
    @classmethod
    def validate_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("required")
        return value

    @field_validator("area")
    @classmethod
    def validate_area(cls, value: str) -> str:
        if value not in AREAS:
            raise ValueError("question_area_invalid")
        return value

    @field_validator("difficulty")
    @classmethod
    def validate_difficulty(cls, value: str) -> str:
        if value not in DIFFICULTIES:
            raise ValueError("question_difficulty_invalid")
        return value

    @field_validator("question_type")
    @classmethod
    def validate_question_type(cls, value: str) -> str:
        if value not in QUESTION_TYPES:
            raise ValueError("question_type_invalid")
        return value


class QuestionCreate(QuestionBase):
    pass


class QuestionUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    statement: str | None = Field(default=None, min_length=1)
    area: str | None = None
    difficulty: str | None = None
    question_type: str | None = None
    time_limit_seconds: int | None = Field(default=None, gt=0)
    total_score: int | None = Field(default=None, ge=0)
    explanation: str | None = Field(default=None, min_length=1)
    configuration: dict | None = None

    @field_validator("title", "statement", "explanation")
    @classmethod
    def validate_text(cls, value: str | None) -> str | None:
        if value is None:
            return value
        value = value.strip()
        if not value:
            raise ValueError("required")
        return value

    @field_validator("area")
    @classmethod
    def validate_area(cls, value: str | None) -> str | None:
        if value is None:
            return value
        if value not in AREAS:
            raise ValueError("question_area_invalid")
        return value

    @field_validator("difficulty")
    @classmethod
    def validate_difficulty(cls, value: str | None) -> str | None:
        if value is None:
            return value
        if value not in DIFFICULTIES:
            raise ValueError("question_difficulty_invalid")
        return value

    @field_validator("question_type")
    @classmethod
    def validate_question_type(cls, value: str | None) -> str | None:
        if value is None:
            return value
        if value not in QUESTION_TYPES:
            raise ValueError("question_type_invalid")
        return value


class QuestionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    statement: str
    area: str
    difficulty: str
    question_type: str
    time_limit_seconds: int
    total_score: int
    explanation: str
    configuration: dict
    status: str
    created_at: datetime
    updated_at: datetime
    deleted_at: datetime | None = None


class QuestionListItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    area: str
    difficulty: str
    question_type: str
    status: str
    total_score: int
    time_limit_seconds: int
    created_at: object
    updated_at: object
    deleted_at: object | None = None


class QuestionMessageResponse(BaseModel):
    message: str
    code: str
    question: QuestionResponse
