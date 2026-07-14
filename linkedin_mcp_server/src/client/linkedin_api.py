from typing import Any

import httpx

from linkedin_mcp_server.src.settings import settings

BASE_URL = "https://linkedin-data-api.p.rapidapi.com"
HEADERS = {
    "x-rapidapi-host": "linkedin-data-api.p.rapidapi.com",
    "x-rapidapi-key": settings.rapidapi_key,
}


class LinkedInAPIClient:
    def __init__(self) -> None:
        self._client = httpx.AsyncClient(
            base_url=BASE_URL,
            headers=HEADERS,
            timeout=30.0,
        )

    async def get_profile(self, profile_url: str) -> dict[str, Any]:
        resp = await self._client.get("/", params={"username": profile_url})
        resp.raise_for_status()
        return dict(resp.json())

    async def get_posts(self, profile_urn: str, start: int = 0, count: int = 10) -> dict[str, Any]:
        resp = await self._client.get(
            "/get-profile-posts",
            params={"username": profile_urn, "start": start},
        )
        resp.raise_for_status()
        return dict(resp.json())

    async def close(self) -> None:
        await self._client.aclose()


linkedin_client = LinkedInAPIClient()
