"""API client for the platform.

TODO: Replace with your platform's API base URL, headers, and methods.
"""

from typing import Any

import httpx

# from _platform_template.src.settings import settings  # TODO: update import path

BASE_URL = "https://api.example.com"


class PlatformAPIClient:
    def __init__(self) -> None:
        self._client = httpx.AsyncClient(
            base_url=BASE_URL,
            timeout=30.0,
        )

    async def get_profile(self, user_id: str) -> dict[str, Any]:
        """TODO: Implement profile fetch."""
        resp = await self._client.get(f"/users/{user_id}")
        resp.raise_for_status()
        return dict(resp.json())

    async def close(self) -> None:
        await self._client.aclose()


# platform_client = PlatformAPIClient()  # TODO: uncomment after configuring
