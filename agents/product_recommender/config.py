from pydantic import BaseModel
class ProductRecommenderConfig(BaseModel):
    model: str = "gpt-4o"
    temperature: float = 0.6
    system_prompt: str