from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from .config import FiltersExtractorConfig
from .schemas import ProductsFilters
from langchain.agents.structured_output import ToolStrategy
import os
import yaml
from pathlib import Path
from dotenv import load_dotenv
load_dotenv()
CURRENT_DIR = Path(__file__).resolve().parent


class FiltersExtractor:
    def __init__(self, config: FiltersExtractorConfig):
        self._model =  ChatOpenAI(
            model=config["model"],
            api_key=os.getenv("GITHUB_TOKEN"),
            base_url="https://models.inference.ai.azure.com",
            temperature=config["temperature"],
        )
        self._agent = create_agent(self._model, system_prompt=config["system_prompt"],response_format=ToolStrategy(ProductsFilters))

    def extract_filters(self, categories,user_message):
        full_prompt=f"user message : {user_message} "
        for category in categories:
            category_file_path = CURRENT_DIR / "categories" / f"{category}.yaml"
            file_content = yaml.safe_load(Path(category_file_path).read_text(encoding="utf-8"))
            full_prompt+=f" category:{file_content["category"]} -   available filters: {file_content["filters"]}"
        response = self._agent.invoke(
                {"messages": {"role": "user", "content": full_prompt}}
            )
        return response["structured_response"]
