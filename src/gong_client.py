import base64
from typing import Any, Dict, List, Optional

import httpx


class GongClient:
    """Client for the Gong API."""

    def __init__(self, access_key: str, secret: str, workspace_id: str):
        self.access_key = access_key
        self.secret = secret
        self.workspace_id = workspace_id
        self.base_url = "https://api.gong.io/v2"
        self.auth_header = self._build_auth_header()

    def _build_auth_header(self) -> str:
        credentials = f"{self.access_key}:{self.secret}"
        encoded = base64.b64encode(credentials.encode()).decode()
        return f"Basic {encoded}"

    async def get_calls(
        self,
        from_date: str,
        to_date: str,
        cursor: Optional[str] = None,
        limit: int = 100,
    ) -> Dict[str, Any]:
        params: Dict[str, Any] = {
            "workspaceId": self.workspace_id,
            "fromDateTime": from_date,
            "toDateTime": to_date,
            "limit": max(1, min(limit, 100)),
        }

        if cursor:
            params["cursor"] = cursor

        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/calls",
                params=params,
                headers={"Authorization": self.auth_header},
                timeout=30.0,
            )
            response.raise_for_status()
            data = response.json()
            records = data.get("records", [])

            return {
                "calls": records,
                "total": len(records),
                "cursor": data.get("cursor"),
            }

    async def get_call_transcript(self, call_id: str) -> Dict[str, Any]:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/calls/{call_id}/transcript",
                headers={"Authorization": self.auth_header},
                timeout=30.0,
            )
            response.raise_for_status()
            return response.json()

    async def search_calls(
        self,
        from_date: str,
        to_date: str,
        search_term: Optional[str] = None,
        ae_name: Optional[str] = None,
        board_name: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        calls = await self.get_calls(from_date, to_date)
        results = calls["calls"]

        if ae_name:
            results = [c for c in results if _contains(c, ae_name)]

        if board_name:
            results = [c for c in results if _contains(c, board_name)]

        if search_term:
            results = [c for c in results if _contains(c, search_term)]

        return results


def _contains(call: Dict[str, Any], value: str) -> bool:
    haystacks = [
        call.get("callName", ""),
        call.get("title", ""),
        call.get("primaryUser", {}).get("name", ""),
    ]
    needle = value.lower()
    return any(needle in str(haystack).lower() for haystack in haystacks)
