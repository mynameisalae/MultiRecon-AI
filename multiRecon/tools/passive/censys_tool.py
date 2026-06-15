from __future__ import annotations

import base64
from urllib.parse import urlencode

from multiRecon.state import ToolResult
from multiRecon.tools.common import fetch_json, result_error, result_ok, result_skipped, start_timer
from multiRecon.tools.decorators import tool


@tool(name="censys_query", description="Query Censys host search for internet assets.")
async def censys_query(
    query: str,
    *,
    api_id: str | None,
    api_secret: str | None,
    timeout_seconds: int = 20,
) -> ToolResult:
    started_at, started_monotonic = start_timer()
    if not api_id or not api_secret:
        return result_skipped(
            tool="censys_query",
            target=query,
            message="CENSYS_API_ID/CENSYS_API_SECRET are not configured.",
            started_at=started_at,
            started_monotonic=started_monotonic,
        )
    token = base64.b64encode(f"{api_id}:{api_secret}".encode("utf-8")).decode("ascii")
    params = urlencode({"q": query, "per_page": 25})
    url = f"https://search.censys.io/api/v2/hosts/search?{params}"
    try:
        payload = await fetch_json(
            url,
            headers={"Authorization": f"Basic {token}"},
            timeout_seconds=timeout_seconds,
        )
    except Exception as exc:
        return result_error(
            tool="censys_query",
            target=query,
            message="Censys query failed.",
            error=str(exc),
            started_at=started_at,
            started_monotonic=started_monotonic,
        )
    hits = payload.get("result", {}).get("hits", [])
    return result_ok(
        tool="censys_query",
        target=query,
        message=f"Censys returned {len(hits)} hosts.",
        data={"hosts": hits, "total": payload.get("result", {}).get("total")},
        started_at=started_at,
        started_monotonic=started_monotonic,
    )
