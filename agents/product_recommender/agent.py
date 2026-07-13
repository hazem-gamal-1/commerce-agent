from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from .config import ProductRecommenderConfig
from .schemas import ProductRecommenderResponse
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
        self._agent = create_agent(self._model, system_prompt=config["system_prompt"], response_format=ToolStrategy(ProductRecommenderResponse))

    def recommend(self, store_slug: str, product, user_message: str):
        variants = search_variants(
            store_slug,
            category_name=product.category,
            filters=product.filters,
            search=user_message,
            limit=5,
        )
        prompt = f"user message: {user_message}\navailable variants: {variants}"
        response = self._agent.invoke(
            {"messages": {"role": "user", "content": prompt}}
        )
        return response["structured_response"].products