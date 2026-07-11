from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from .config import TaskPlannerConfig
from .schemas import TaskplannerResponse
from langchain.agents.structured_output import ToolStrategy
import os
from dotenv import load_dotenv
load_dotenv()

class TaskPlanner:
    def __init__(self, config: TaskPlannerConfig):
        self._model = ChatOpenAI(
            model=config["model"],
            api_key=os.getenv("GITHUB_TOKEN"),
            base_url="https://models.inference.ai.azure.com",
            temperature=config["temperature"],
        )
        self._agent = create_agent(self._model, system_prompt=config["system_prompt"],response_format=ToolStrategy(TaskplannerResponse))

    def plan(self, request:str):
        response = self._agent.invoke(
            {"messages": {"role": "user", "content": request}}
        )
        return response["structured_response"].Tasks
