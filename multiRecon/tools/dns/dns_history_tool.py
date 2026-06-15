from __future__ import annotations

from multiRecon.state import ToolResult
from multiRecon.tools.common import fetch_json, result_error, result_ok, result_skipped, start_timer
from multiRecon.tools.decorators import tool
from multiRecon.utils.scope import target_to_host


@tool(name="dns_history_check", description="Check SecurityTrails for historical DNS names.")
async def dns_history_check(
    target: str,
    *,
    api_key: str | None,
    timeout_seconds: int = 20,
) -> ToolResult:
    started_at, started_monotonic = start_timer()
    domain = target_to_host(target)
    if not api_key:
        return result_skipped(
            tool="dns_history_check",
            target=domain,
            message="SECURITYTRAILS_API_KEY is not configured.",
            started_at=started_at,
            started_monotonic=started_monotonic,
        )
    url = f"https://api.securitytrails.com/v1/history/{domain}/dns/a"
    try:
        payload = await fetch_json(
            url,
            headers={"APIKEY": api_key},
            timeout_seconds=timeout_seconds,
        )
    except Exception as exc:
        return result_error(
            tool="dns_history_check",
            target=domain,
            message="SecurityTrails query failed.",
            error=str(exc),
            started_at=started_at,
            started_monotonic=started_monotonic,
        )
    return result_ok(
        tool="dns_history_check",
        target=domain,
        message="SecurityTrails history query completed.",
        data={"history": payload.get("records", [])},
        started_at=started_at,
        started_monotonic=started_monotonic,
    )
