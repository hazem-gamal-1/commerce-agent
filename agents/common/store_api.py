import os
import httpx

TOOL_BASE_URL = os.getenv("TOOL_BASE_URL", "http://localhost:3000/api/v1/internal/llm")

def get_category_filters(store_slug: str, category_name: str) -> list[dict]:
    url = f"{TOOL_BASE_URL}/stores/{store_slug}/categories/{category_name}/filters"
    resp = httpx.get(url, timeout=10)
    resp.raise_for_status()
    data = resp.json()
    return data["data"]["filters"] if data.get("success") else []

def search_variants(store_slug: str, category_name: str = None, filters: dict = None,
                     search: str = None, max_price: float = None, limit: int = 5) -> list[dict]:
    url = f"{TOOL_BASE_URL}/stores/{store_slug}/variants/search"
    payload = {"limit": limit}
    if category_name: payload["categoryName"] = category_name
    if filters: payload["filters"] = filters
    if search: payload["search"] = search
    if max_price: payload["maxPrice"] = max_price
    resp = httpx.post(url, json=payload, timeout=10)
    resp.raise_for_status()
    data = resp.json()
    return data["data"]["variants"] if data.get("success") else []