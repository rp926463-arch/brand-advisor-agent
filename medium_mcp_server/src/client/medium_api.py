from typing import Any

import httpx

from medium_mcp_server.src.settings import settings

BASE_URL = "https://medium2.p.rapidapi.com"
HEADERS = {
    "x-rapidapi-host": "medium2.p.rapidapi.com",
    "x-rapidapi-key": settings.rapidapi_key,
}


class MediumAPIClient:
    def __init__(self) -> None:
        self._client = httpx.AsyncClient(
            base_url=BASE_URL,
            headers=HEADERS,
            timeout=30.0,
        )

    async def get_user_id(self, username: str) -> str:
        resp = await self._client.get(f"/user/id_for/{username}")
        resp.raise_for_status()
        return str(resp.json()["id"])

    async def get_user(self, user_id: str) -> dict[str, Any]:
        resp = await self._client.get(f"/user/{user_id}")
        resp.raise_for_status()
        return dict(resp.json())

    async def get_user_articles(self, user_id: str) -> list[str]:
        resp = await self._client.get(f"/user/{user_id}/articles")
        resp.raise_for_status()
        return list(resp.json().get("associated_articles", []))

    async def get_article(self, article_id: str) -> dict[str, Any]:
        resp = await self._client.get(f"/article/{article_id}")
        resp.raise_for_status()
        return dict(resp.json())

    async def get_top_articles(self, user_id: str) -> list[str]:
        resp = await self._client.get(f"/user/{user_id}/top_articles")
        resp.raise_for_status()
        return list(resp.json().get("top_articles", []))

    async def close(self) -> None:
        await self._client.aclose()


medium_client = MediumAPIClient()
