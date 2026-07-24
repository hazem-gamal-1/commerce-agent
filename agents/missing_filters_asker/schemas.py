from pydantic import BaseModel, Field


class Question(BaseModel):
    category: str
    filter_key: str
    question: str
    values: list[str] = Field(default_factory=list)


class MissingFiltersAskerResponse(BaseModel):
    questions: list[Question]
