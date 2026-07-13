from .config import FiltersExtractorConfig
from .schemas import ProductsFilters
from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from langchain.agents.structured_output import ToolStrategy
from ..common.store_api import get_category_filters
import os
from dotenv import load_dotenv
load_dotenv()


class FiltersExtractor:
    def __init__(self, config: FiltersExtractorConfig):
        self._model = ChatOpenAI(
            model=config["model"],
            api_key=os.getenv("GITHUB_TOKEN"),
            base_url="https://models.inference.ai.azure.com",
            temperature=config["temperature"],
        )
        self._agent = create_agent(self._model, system_prompt=config["system_prompt"], response_format=ToolStrategy(ProductsFilters))

    def extract_filters(self, categories, user_message, store_slug):
        full_prompt = f"user message : {user_message} "
        for category in categories:
            available_filters = get_category_filters(store_slug, category)
            full_prompt += f" category:{category} - available filters: {available_filters}"
        response = self._agent.invoke(
            {"messages": {"role": "user", "content": full_prompt}}
        )
        return response["structured_response"]