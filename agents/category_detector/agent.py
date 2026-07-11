from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from .config import CategoryDetectorConfig
from .schemas import CategoryDetectorResponse
from langchain.agents.structured_output import ToolStrategy
import os
from dotenv import load_dotenv
load_dotenv()


class CategoryDetector:
    def __init__(self, config: CategoryDetectorConfig):
        self._model = ChatOpenAI(
            model=config["model"],
            api_key=os.getenv("GITHUB_TOKEN"),
            base_url="https://models.inference.ai.azure.com",
            temperature=config["temperature"],
        )
        self._agent = create_agent(self._model, system_prompt=config["system_prompt"],response_format=ToolStrategy(CategoryDetectorResponse))

    def detect_categories(self, request:str):
        response = self._agent.invoke(
            {"messages": {"role": "user", "content": request}}
        )
        return response["structured_response"].categories
