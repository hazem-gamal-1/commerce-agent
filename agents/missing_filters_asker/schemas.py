from pydantic import BaseModel

class Question(BaseModel):
    category: str
    filter_key: str
    question: str

class MissingFiltersAskerResponse(BaseModel):
    questions: list[Question]