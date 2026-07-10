from pydantic import BaseModel
from typing import Literal

TaskType = Literal[
    "knowledge",
    "order_tracking",
    "product_search",
]


class Task(BaseModel):
    id:int
    task:str 
    task_type:TaskType

class TaskplannerResponse(BaseModel):
    Tasks:list[Task]


