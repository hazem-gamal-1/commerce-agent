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
        self._agent = create_agent(
            self._model,
            system_prompt=config["system_prompt"],
            response_format=ToolStrategy(CategoryDetectorResponse),
        )

    def detect_categories(
        self,
        request: str,
        available_categories: list[str],
        catalog: list[dict] | None = None,
    ):
        if not available_categories:
            return []

        # Enrich prompt with filter hints (e.g. type=Mouse) so "Gaming Mouse"
        # can map to a store category like "Accessories".
        catalog_lines = []
        for entry in catalog or []:
            name = entry.get("name")
            if not name:
                continue
            hints = []
            for f in entry.get("filters") or []:
                key = f.get("key")
                values = f.get("values") or []
                if key and values:
                    hints.append(f"{key}={values[:12]}")
            if hints:
                catalog_lines.append(f"- {name}: {'; '.join(hints)}")
            else:
                catalog_lines.append(f"- {name}")

        catalog_block = (
            "\n".join(catalog_lines)
            if catalog_lines
            else "\n".join(f"- {n}" for n in available_categories)
        )

        prompt = (
            f"available categories (with sample filter values):\n{catalog_block}\n\n"
            f"user request: {request}\n\n"
            "Map the user's product intent to one or more available category names.\n"
            "Use product type hints (e.g. Mouse, Keyboard, Headset) when the "
            "category name is broad (e.g. Accessories).\n"
            "Return only exact category names from the available list."
        )
        response = self._agent.invoke(
            {"messages": {"role": "user", "content": prompt}}
        )
        detected = response["structured_response"].categories or []
        allowed = set(available_categories)
        matched = [name for name in detected if name in allowed]

        # Fallback: single-category store → always use it
        if not matched and len(available_categories) == 1:
            return list(available_categories)

        return matched
