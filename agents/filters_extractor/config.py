from pydantic import BaseModel
class FiltersExtractorConfig(BaseModel):
    model: str = "gpt-5"
    temperature: float = 0.6
    system_prompt:str