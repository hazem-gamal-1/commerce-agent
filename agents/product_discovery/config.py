from pydantic import BaseModel
class ProductDiscoveryConfig(BaseModel):
    model: str = "gpt-5"
    temperature: float = 0.6
    system_prompt:str