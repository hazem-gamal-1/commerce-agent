from agents.task_planner.agent import TaskPlanner
from fastapi import FastAPI
from pydantic import BaseModel
import yaml
from pathlib import Path
app=FastAPI()
class MessagePayload(BaseModel):
    user_id: str
    message: str

task_planner_config=yaml.safe_load(Path("agents\\task_planner\\task_planner.yaml").read_text(encoding="utf-8"))
task_planner=TaskPlanner(config=task_planner_config)


task_planner_config=yaml.safe_load(Path("agents\\task_planner\\task_planner.yaml").read_text(encoding="utf-8"))
task_planner=TaskPlanner(config=task_planner_config)
@app.post("/chat")
def chat_reply(request:MessagePayload):
    response={}
    message=request.message
    tasks=task_planner.plan(message)
    for id,task in enumerate(tasks):
        if task["TaskType"]=="product_search":
            response.update({id:{"task":task,"result":"success"}})
        else:
            response.update({id:{"task":task,"result":"not implemented"}})

    return response