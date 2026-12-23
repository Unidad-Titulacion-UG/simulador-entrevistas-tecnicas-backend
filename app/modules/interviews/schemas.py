from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


InterviewArea = Literal["frontend", "backend", "bases_de_datos"]
InterviewDifficulty = Literal["basico", "intermedio", "avanzado"]


class InterviewCreate(BaseModel):
    title: str = Field(min_length=1, max_length=150)
    description: str | None = Field(default=None, max_length=1000)
    area: InterviewArea
    difficulty: InterviewDifficulty
    duration_minutes: int = Field(gt=0, le=300)
    is_active: bool = True


class InterviewUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=150)
    description: str | None = Field(default=None, max_length=1000)
    area: InterviewArea | None = None
    difficulty: InterviewDifficulty | None = None
    duration_minutes: int | None = Field(default=None, gt=0, le=300)
    is_active: bool | None = None


class InterviewResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str | None
    area: str
    difficulty: str
    duration_minutes: int
    is_active: bool
    created_at: datetime
    updated_at: datetime
