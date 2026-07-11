from agents.task_planner.agent import TaskPlanner
from agents.product_discovery.agent import ProductDiscovery
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from pydantic import BaseModel
import yaml
from pathlib import Path

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://task-planner-ui-rho.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class MessagePayload(BaseModel):
    user_id: str
    message: str


BASE_DIR = Path(__file__).resolve().parent.parent

task_planner_config = yaml.safe_load(
    Path(BASE_DIR, "agents", "task_planner", "task_planner.yaml").read_text(
        encoding="utf-8"
    )
)
task_planner = TaskPlanner(config=task_planner_config)


product_discovery_config = yaml.safe_load(
    Path(BASE_DIR, "agents", "product_discovery", "product_discovery.yaml").read_text(
        encoding="utf-8"
    )
)

product_discovery = ProductDiscovery(config=product_discovery_config)


@app.post("/chat")
def chat_reply(request: MessagePayload):
    response = {}
    message = request.message
    tasks = task_planner.plan(message)
    print(tasks)
    for id, task in enumerate(tasks):
        if task.task_type == "product_search":
            filters = product_discovery.recommend_products(task.task)
            response.update(
                {id: {"task_details": task, "response": filters, "result": "success"}}
            )
        else:
            response.update({id: {"task_details": task, "result": "not implemented"}})

    return response
