from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from .config import ProductRecommenderConfig
from .schemas import ProductRecommenderResponse, RecommendedProduct
from langchain.agents.structured_output import ToolStrategy
from ..common.store_api import search_variants
import os
from dotenv import load_dotenv
load_dotenv()


class ProductRecommender:
    def __init__(self, config: ProductRecommenderConfig):
        self._model = ChatOpenAI(
            model=config["model"],
            api_key=os.getenv("GITHUB_TOKEN"),
            base_url="https://models.inference.ai.azure.com",
            temperature=config["temperature"],
        )
        self._agent = create_agent(
            self._model,
            system_prompt=config["system_prompt"],
            response_format=ToolStrategy(ProductRecommenderResponse),
        )

    def recommend(self, store_slug: str, product, user_message: str):
        # Avoid full-sentence title search ("i need a gaming mouse") which
        # fails contains-match. Prefer attribute filters; use a short search
        # hint only when filters are empty.
        filters = getattr(product, "filters", None) or {}
        search = None
        if not filters:
            search = user_message
        elif isinstance(filters.get("type"), str):
            search = filters["type"]

        variants = search_variants(
            store_slug,
            category_name=product.category,
            filters=filters or None,
            search=search,
            limit=5,
        )
        prompt = f"user message: {user_message}\navailable variants: {variants}"
        response = self._agent.invoke(
            {"messages": {"role": "user", "content": prompt}}
        )
        picks = response["structured_response"].products

        # Re-attach catalog fields the LLM may drop (cover, attributes, stock)
        by_slug = {
            v.get("productSlug"): v
            for v in variants
            if isinstance(v, dict) and v.get("productSlug")
        }
        enriched = []
        for pick in picks:
            raw = by_slug.get(pick.productSlug) or {}
            data = pick.model_dump()
            data["cover"] = raw.get("cover") or data.get("cover") or ""
            data["orignalPrice"] = raw.get("orignalPrice", data.get("orignalPrice"))
            data["stock"] = raw.get("stock", data.get("stock"))
            data["stockStatus"] = raw.get("stockStatus") or data.get("stockStatus")
            data["attributes"] = raw.get("attributes") or data.get("attributes") or {}
            if isinstance(raw.get("currentPrice"), (int, float)):
                data["currentPrice"] = raw["currentPrice"]
            if raw.get("productTitle"):
                data["productTitle"] = raw["productTitle"]
            enriched.append(RecommendedProduct(**data))
        return enriched
