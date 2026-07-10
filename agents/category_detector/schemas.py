from pydantic import BaseModel
from typing import Literal

category = Literal["tv", "refrigerator", "washer", None]


class CategoryDetectorResponse(BaseModel):
    categories: list[category]
