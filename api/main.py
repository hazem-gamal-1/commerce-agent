from agents.task_planner.agent import TaskPlanner
from agents.category_detector.agent import CategoryDetector
from agents.filters_extractor.agent import FiltersExtractor
from agents.missing_filters_asker.agent import MissingFiltersAsker
from agents.product_recommender.agent import ProductRecommender
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from pydantic import BaseModel
from typing import Any
import yaml
from pathlib import Path

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://task-planner-ui-rho.vercel.app"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class MessagePayload(BaseModel):
    user_id: str
    message: str
    store_slug: str


class ProductFilterInput(BaseModel):
    category: str
    filters: dict[str, Any]


class RecommendPayload(BaseModel):
    user_id: str
    message: str
    store_slug: str
    products: list[ProductFilterInput]


BASE_DIR = Path(__file__).resolve().parent.parent


def load_cfg(*parts):
    return yaml.safe_load(Path(BASE_DIR, "agents", *parts).read_text(encoding="utf-8"))


task_planner = TaskPlanner(config=load_cfg("task_planner", "task_planner.yaml"))
category_detector = CategoryDetector(config=load_cfg("category_detector", "category_detector.yaml"))
filters_extractor = FiltersExtractor(config=load_cfg("filters_extractor", "filters_extractor.yaml"))
missing_filters_asker = MissingFiltersAsker(config=load_cfg("missing_filters_asker", "missing_filters_asker.yaml"))
product_recommender = ProductRecommender(config=load_cfg("product_recommender", "product_recommender.yaml"))


@app.post("/chat")
def chat_reply(request: MessagePayload):
    response = {}
    tasks = task_planner.plan(request.message)

    for id, task in enumerate(tasks):
        if task.task_type != "product_search":
            response.update({id: {"task_details": task, "result": "not implemented"}})
            continue

        categories = category_detector.detect_categories(task.task)
        products_filters = filters_extractor.extract_filters(categories, task.task, request.store_slug)
        products = products_filters.products  # list[Product] — category, filters, missing_filters

        needs_clarification = [p for p in products if p.missing_filters]
        questions = missing_filters_asker.ask(task.task, needs_clarification) if needs_clarification else []

        result = {"task_details": task}
        result["result"] = "needs_clarification"
        result["questions"] = questions
        # NEW: return what was already extracted, so the backend can merge
        # it with the user's answers before calling /recommend
        result["products"] = [
            {"category": p.category, "filters": p.filters, "missing_filters": p.missing_filters}
            for p in products
        ]

        response.update({id: result})

    return response


@app.post("/recommend")
def recommend(request: RecommendPayload):
    recommendations = []
    for product in request.products:
        recommendations.extend(
            product_recommender.recommend(request.store_slug, product, request.message)
        )

    return {
        "result": "success",
        "recommendations": recommendations,
    }