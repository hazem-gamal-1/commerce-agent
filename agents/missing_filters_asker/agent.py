from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from .config import MissingFiltersAskerConfig
from .schemas import MissingFiltersAskerResponse
from langchain.agents.structured_output import ToolStrategy
import os
from dotenv import load_dotenv
load_dotenv()


class MissingFiltersAsker:
    def __init__(self, config: MissingFiltersAskerConfig):
        self._model = ChatOpenAI(
            model=config["model"],
            api_key=os.getenv("GITHUB_TOKEN"),
            base_url="https://models.inference.ai.azure.com",
            temperature=config["temperature"],
        )
        self._agent = create_agent(self._model, system_prompt=config["system_prompt"], response_format=ToolStrategy(MissingFiltersAskerResponse))

    def ask(self, user_message: str, products: list):
        prompt = f"user message: {user_message}\nproducts: {[p.dict() for p in products]}"
        response = self._agent.invoke(
            {"messages": {"role": "user", "content": prompt}}
        )
        return response["structured_response"].questions