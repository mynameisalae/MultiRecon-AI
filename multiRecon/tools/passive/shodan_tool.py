from __future__ import annotations

from urllib.parse import urlencode

from multiRecon.state import ToolResult
from multiRecon.tools.common import fetch_json, result_error, result_ok, result_skipped, start_timer
from multiRecon.tools.decorators import tool


@tool(name="shodan_search", description="Search Shodan for exposed services.")
async def shodan_search(
    query: str,
    *,
    api_key: str | None,
    timeout_seconds: int = 20,
) -> ToolResult:
    started_at, started_monotonic = start_timer()
    if not api_key:
        return result_skipped(
            tool="shodan_search",
            target=query,
            message="SHODAN_API_KEY is not configured.",
            started_at=started_at,
            started_monotonic=started_monotonic,
        )
    params = urlencode({"key": api_key, "query": query})
    url = f"https://api.shodan.io/shodan/host/search?{params}"
    try:
        payload = await fetch_json(url, timeout_seconds=timeout_seconds)
    except Exception as exc:
        return result_error(
            tool="shodan_search",
            target=query,
            message="Shodan query failed.",
            error=str(exc),
            started_at=started_at,
            started_monotonic=started_monotonic,
        )

    services = []
    ips: set[str] = set()
    technologies: set[str] = set()
    cves: set[str] = set()
    for match in payload.get("matches", []):
        ip = match.get("ip_str") or match.get("ip")
        if ip:
            ips.add(str(ip))
        service = {
            "ip": ip,
            "port": match.get("port"),
            "transport": match.get("transport"),
            "hostnames": match.get("hostnames", []),
            "org": match.get("org"),
            "product": match.get("product"),
            "version": match.get("version"),
        }
        services.append(service)
        for value in (match.get("product"), match.get("devicetype")):
            if value:
                technologies.add(str(value))
        vulns = match.get("vulns") or {}
        if isinstance(vulns, dict):
            cves.update(vulns.keys())

    return result_ok(
        tool="shodan_search",
        target=query,
        message=f"Shodan returned {len(services)} services.",
        data={
            "ips": sorted(ips),
            "services": services,
            "technologies": sorted(technologies),
            "cves": sorted(cves),
            "total": payload.get("total", len(services)),
        },
        started_at=started_at,
        started_monotonic=started_monotonic,
    )
