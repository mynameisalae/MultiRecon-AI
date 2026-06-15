from __future__ import annotations

from urllib.parse import urlencode

from multiRecon.state import ToolResult
from multiRecon.tools.common import fetch_json, result_error, result_ok, result_skipped, start_timer
from multiRecon.tools.decorators import tool


@tool(name="google_dork", description="Run a Google dork through SerpAPI.")
async def google_dork(
    query: str,
    *,
    api_key: str | None,
    timeout_seconds: int = 20,
) -> ToolResult:
    started_at, started_monotonic = start_timer()
    if not api_key:
        return result_skipped(
            tool="google_dork",
            target=query,
            message="SERPAPI_API_KEY is not configured.",
            started_at=started_at,
            started_monotonic=started_monotonic,
        )
    params = urlencode({"engine": "google", "q": query, "api_key": api_key})
    try:
        payload = await fetch_json(f"https://serpapi.com/search.json?{params}", timeout_seconds=timeout_seconds)
    except Exception as exc:
        return result_error(
            tool="google_dork",
            target=query,
            message="SerpAPI query failed.",
            error=str(exc),
            started_at=started_at,
            started_monotonic=started_monotonic,
        )
    organic = payload.get("organic_results", [])
    return result_ok(
        tool="google_dork",
        target=query,
        message=f"SerpAPI returned {len(organic)} organic results.",
        data={"results": organic},
        started_at=started_at,
        started_monotonic=started_monotonic,
    )
