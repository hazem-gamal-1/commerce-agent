from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from langchain.tools import tool
from .config import ProductDiscoveryConfig
from .schemas import ProductFilters
from langchain.agents.structured_output import ToolStrategy
import os
from ..category_detector.agent import CategoryDetector
from ..filters_extractor.agent import FiltersExtractor
from pathlib import Path
import yaml
from dotenv import load_dotenv
load_dotenv()

CURRENT_DIR = Path(__file__).resolve().parent

CATEGORY_DETECTOR_YAML = CURRENT_DIR.parent / "category_detector" / "category_detector.yaml"
FILTERS_EXTRACTOR_YAML = CURRENT_DIR.parent / "filters_extractor" / "filters_extractor.yaml"

category_detector_config = yaml.safe_load(CATEGORY_DETECTOR_YAML.read_text(encoding="utf-8"))
filters_extractor_config = yaml.safe_load(FILTERS_EXTRACTOR_YAML.read_text(encoding="utf-8"))

category_detector = CategoryDetector(config=category_detector_config)
filters_extractor = FiltersExtractor(config=filters_extractor_config)



class ProductDiscovery:
    def __init__(self, config: ProductDiscoveryConfig):
        self._model = ChatOpenAI(
            model=config["model"],
            api_key=os.getenv("GITHUB_TOKEN"),
            base_url="https://models.inference.ai.azure.com",
            temperature=config["temperature"],
        )
        self._agent = create_agent(self._model, system_prompt=config["system_prompt"],response_format=ToolStrategy(ProductFilters))

    def recommend_products(self, request:str):
        categories=category_detector.detect_categories(request)
        filters=filters_extractor.extract_filters(categories,request)
        return filters
    

