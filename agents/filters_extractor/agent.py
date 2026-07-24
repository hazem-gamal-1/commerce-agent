from .config import FiltersExtractorConfig
from .schemas import ProductsFilters
from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from langchain.agents.structured_output import ToolStrategy
from ..common.store_api import catalog_filters_for_category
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
        self._agent = create_agent(
            self._model,
            system_prompt=config["system_prompt"],
            response_format=ToolStrategy(ProductsFilters),
        )

    def extract_filters(self, categories, user_message, store_slug):
        categories = [c for c in categories if c]
        if not categories:
            return ProductsFilters(products=[])

        # Filters come from the cached store catalog (loaded once per store)
        full_prompt = f"user message : {user_message} "
        for category in categories:
            available_filters = catalog_filters_for_category(store_slug, category)
            # Skip empty-value filters so the model does not mark them as missing
            usable = [
                f for f in available_filters if (f.get("values") or [])
            ]
            full_prompt += f" category:{category} - available filters: {usable}"
        response = self._agent.invoke(
            {"messages": {"role": "user", "content": full_prompt}}
        )
        return response["structured_response"]
