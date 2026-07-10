from pydantic import BaseModel
from typing import Any


class Product(BaseModel):
    category: str
    filters: dict[str, Any]
    missing_required_filters: list[str]


class ProductsFilters(BaseModel):
    products: list[Product]
