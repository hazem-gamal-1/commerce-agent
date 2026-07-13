from pydantic import BaseModel

class RecommendedProduct(BaseModel):
    productTitle: str
    productSlug: str
    currentPrice: float
    reason: str

class ProductRecommenderResponse(BaseModel):
    products: list[RecommendedProduct]