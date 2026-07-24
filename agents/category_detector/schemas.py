from pydantic import BaseModel


class CategoryDetectorResponse(BaseModel):
    """Category names must match the store catalog exactly."""

    categories: list[str]
