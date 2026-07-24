from agents.task_planner.agent import TaskPlanner
from agents.category_detector.agent import CategoryDetector
from agents.filters_extractor.agent import FiltersExtractor
from agents.missing_filters_asker.agent import MissingFiltersAsker
from agents.product_recommender.agent import ProductRecommender
from agents.common.store_api import (
    catalog_category_names,
    catalog_filters_for_category,
    get_store_catalog_filters,
)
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

    # Load store catalog once (cached by store_slug with TTL)
    catalog = get_store_catalog_filters(request.store_slug)
    available_categories = catalog_category_names(request.store_slug)

    for id, task in enumerate(tasks):
        if task.task_type != "product_search":
            response.update({id: {"task_details": task, "result": "not implemented"}})
            continue

        categories = category_detector.detect_categories(
            task.task, available_categories, catalog
        )
        products_filters = filters_extractor.extract_filters(
            categories, task.task, request.store_slug
        )
        products = products_filters.products

        needs_clarification = [p for p in products if p.missing_filters]
        questions = (
            missing_filters_asker.ask(task.task, needs_clarification)
            if needs_clarification
            else []
        )

        # Attach catalog values so the client can render select options
        enriched_questions = []
        for q in questions:
            values: list[str] = []
            for entry in catalog_filters_for_category(
                request.store_slug, q.category
            ):
                if entry.get("key") == q.filter_key:
                    values = list(entry.get("values") or [])
                    break
            enriched_questions.append(
                {
                    "category": q.category,
                    "filter_key": q.filter_key,
                    "question": q.question,
                    "values": values,
                }
            )

        result = {"task_details": task}
        result["result"] = "needs_clarification"
        result["questions"] = enriched_questions
        result["products"] = [
            {
                "category": p.category,
                "filters": p.filters,
                "missing_filters": p.missing_filters,
            }
            for p in products
        ]

        response.update({id: result})

    return response


@app.post("/recommend")
def recommend(request: RecommendPayload):
    recommendations = []
    for product in request.products:
        recommendations.extend(
            product_recommender.recommend(
                request.store_slug, product, request.message
            )
        )

    return {
        "result": "success",
        "recommendations": recommendations,
    }
