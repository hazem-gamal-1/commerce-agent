from pydantic import BaseModel
from typing import Any


class ProductFilters(BaseModel):
    category: str
    filters: dict[str, Any]
    missing_required_filters: list[str]