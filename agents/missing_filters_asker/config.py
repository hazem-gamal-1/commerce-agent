from pydantic import BaseModel
class MissingFiltersAskerConfig(BaseModel):
    model: str = "gpt-4o"
    temperature: float = 0.6
    system_prompt: str