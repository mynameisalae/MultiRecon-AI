from __future__ import annotations

from urllib.parse import urlencode

from multiRecon.state import ToolResult
from multiRecon.tools.common import fetch_json, result_error, result_ok, start_timer
from multiRecon.tools.decorators import tool
from multiRecon.utils.scope import target_to_host


@tool(name="certificate_transparency", description="Collect subdomains from certificate transparency logs.")
async def certificate_transparency(target: str, *, timeout_seconds: int = 30) -> ToolResult:
    started_at, started_monotonic = start_timer()
    domain = target_to_host(target)
    params = urlencode({"q": f"%.{domain}", "output": "json"})
    try:
        payload = await fetch_json(f"https://crt.sh/?{params}", timeout_seconds=timeout_seconds)
    except Exception as exc:
        return result_error(
            tool="certificate_transparency",
            target=domain,
            message="crt.sh query failed.",
            error=str(exc),
            started_at=started_at,
            started_monotonic=started_monotonic,
        )
    if isinstance(payload, dict):
        rows = [payload]
    else:
        rows = payload
    subdomains: set[str] = set()
    for row in rows:
        for name in str(row.get("name_value", "")).splitlines():
            cleaned = name.lower().lstrip("*.").rstrip(".")
            if cleaned == domain or cleaned.endswith("." + domain):
                subdomains.add(cleaned)
    return result_ok(
        tool="certificate_transparency",
        target=domain,
        message=f"Certificate transparency returned {len(subdomains)} names.",
        data={"subdomains": sorted(subdomains)},
        started_at=started_at,
        started_monotonic=started_monotonic,
    )
