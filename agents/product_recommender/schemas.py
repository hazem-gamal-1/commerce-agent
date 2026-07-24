from pydantic import BaseModel, Field


class RecommendedProduct(BaseModel):
    productTitle: str
    productSlug: str
    currentPrice: float
    reason: str
    cover: str = ""
    orignalPrice: float | None = None
    stock: int | None = None
    stockStatus: str | None = None
    attributes: dict = Field(default_factory=dict)


class ProductRecommenderResponse(BaseModel):
    products: list[RecommendedProduct]
