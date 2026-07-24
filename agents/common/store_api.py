import os
import time
import httpx

TOOL_BASE_URL = os.getenv("TOOL_BASE_URL", "http://localhost:3000/api/v1/internal/llm")

# store_slug -> { "fetched_at": float, "categories": [ { "name", "filters" }, ... ] }
_catalog_cache: dict[str, dict] = {}
_CATALOG_TTL_SEC = int(os.getenv("CATALOG_FILTERS_TTL_SEC", "600"))


def get_store_catalog_filters(store_slug: str, force_refresh: bool = False) -> list[dict]:
    """
    Load all categories + filters for a store once, then reuse from memory.
    Cache key = store_slug (shared across users of the same store).
    """
    now = time.time()
    cached = _catalog_cache.get(store_slug)
    if (
        not force_refresh
        and cached
        and now - cached["fetched_at"] < _CATALOG_TTL_SEC
    ):
        return cached["categories"]

    url = f"{TOOL_BASE_URL}/stores/{store_slug}/catalog-filters"
    resp = httpx.get(url, timeout=30)
    resp.raise_for_status()
    data = resp.json()
    categories = []
    if data.get("success"):
        categories = list(data.get("data", {}).get("categories") or [])

    _catalog_cache[store_slug] = {
        "fetched_at": now,
        "categories": categories,
    }
    return categories


def catalog_category_names(store_slug: str) -> list[str]:
    return [
        c["name"]
        for c in get_store_catalog_filters(store_slug)
        if c.get("name")
    ]


def catalog_filters_for_category(store_slug: str, category_name: str) -> list[dict]:
    for entry in get_store_catalog_filters(store_slug):
        if entry.get("name") == category_name:
            return list(entry.get("filters") or [])
    return []


def get_category_filters(store_slug: str, category_name: str) -> list[dict]:
    """Prefer cached catalog; fall back to per-category endpoint."""
    # Ensure catalog is loaded
    get_store_catalog_filters(store_slug)
    names = catalog_category_names(store_slug)
    if category_name in names:
        return catalog_filters_for_category(store_slug, category_name)

    url = f"{TOOL_BASE_URL}/stores/{store_slug}/categories/{category_name}/filters"
    resp = httpx.get(url, timeout=10)
    if resp.status_code == 404:
        return []
    resp.raise_for_status()
    data = resp.json()
    return data["data"]["filters"] if data.get("success") else []


def search_variants(
    store_slug: str,
    category_name: str = None,
    filters: dict = None,
    search: str = None,
    max_price: float = None,
    limit: int = 5,
) -> list[dict]:
    url = f"{TOOL_BASE_URL}/stores/{store_slug}/variants/search"
    payload = {"limit": limit}
    if category_name:
        payload["categoryName"] = category_name
    if filters:
        payload["filters"] = filters
    if search:
        payload["search"] = search
    if max_price:
        payload["maxPrice"] = max_price
    resp = httpx.post(url, json=payload, timeout=10)
    if resp.status_code == 404:
        return []
    resp.raise_for_status()
    data = resp.json()
    return data["data"]["variants"] if data.get("success") else []
