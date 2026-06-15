from __future__ import annotations

from typing import Any

from multiRecon.state import ToolResult
from multiRecon.tools.common import fetch_json, result_error, result_ok, result_skipped, start_timer
from multiRecon.tools.decorators import tool


@tool(name="hexstrike_mcp", description="Call a HexStrike MCP-compatible endpoint.")
async def hexstrike_call(
    action: str,
    *,
    target: str,
    parameters: dict[str, Any] | None = None,
    base_url: str | None,
    api_key: str | None = None,
    timeout_seconds: int = 60,
) -> ToolResult:
    started_at, started_monotonic = start_timer()
    if not base_url:
        return result_skipped(
            tool="hexstrike_mcp",
            target=target,
            message="HEXSTRIKE_MCP_URL is not configured.",
            started_at=started_at,
            started_monotonic=started_monotonic,
        )
    headers = {"Authorization": f"Bearer {api_key}"} if api_key else {}
    payload = {
        "jsonrpc": "2.0",
        "id": "multirecon",
        "method": action,
        "params": {"target": target, **(parameters or {})},
    }
    try:
        response = await fetch_json(
            base_url.rstrip("/"),
            method="POST",
            headers=headers,
            payload=payload,
            timeout_seconds=timeout_seconds,
        )
    except Exception as exc:
        return result_error(
            tool="hexstrike_mcp",
            target=target,
            message="HexStrike MCP call failed.",
            error=str(exc),
            started_at=started_at,
            started_monotonic=started_monotonic,
        )
    return result_ok(
        tool="hexstrike_mcp",
        target=target,
        message="HexStrike MCP call completed.",
        data={"response": response},
        started_at=started_at,
        started_monotonic=started_monotonic,
    )
