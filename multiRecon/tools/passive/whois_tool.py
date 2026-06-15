from __future__ import annotations

import ipaddress
import re

from multiRecon.state import ToolResult
from multiRecon.tools.common import fetch_json, result_error, result_ok, start_timer
from multiRecon.tools.decorators import tool
from multiRecon.utils.scope import target_to_host
from multiRecon.utils.subprocess import command_exists, run_command


EMAIL_PATTERN = re.compile(r"[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}", re.IGNORECASE)


def _parse_whois(raw: str) -> dict[str, object]:
    data: dict[str, object] = {
        "emails": sorted(set(EMAIL_PATTERN.findall(raw))),
        "name_servers": [],
    }
    for line in raw.splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        normalized = key.strip().lower()
        value = value.strip()
        if not value:
            continue
        if normalized in {"registrar", "registrar name"}:
            data.setdefault("registrar", value)
        if normalized in {"orgname", "organization", "registrant organization"}:
            data.setdefault("organization", value)
        if normalized in {"name server", "nserver"}:
            current = data.setdefault("name_servers", [])
            if isinstance(current, list):
                current.append(value.lower())
    if isinstance(data.get("name_servers"), list):
        data["name_servers"] = sorted(set(data["name_servers"]))  # type: ignore[index]
    return data


@tool(name="whois_lookup", description="Run WHOIS or RDAP lookup for a target.")
async def whois_lookup(target: str, *, timeout_seconds: int = 20) -> ToolResult:
    started_at, started_monotonic = start_timer()
    host = target_to_host(target)
    if command_exists("whois"):
        command = await run_command(["whois", host], timeout_seconds=timeout_seconds)
        if command.exit_code == 0 and command.stdout.strip():
            return result_ok(
                tool="whois_lookup",
                target=host,
                message="WHOIS lookup completed.",
                data=_parse_whois(command.stdout),
                raw=command.stdout,
                exit_code=command.exit_code,
                started_at=started_at,
                started_monotonic=started_monotonic,
            )

    try:
        try:
            ipaddress.ip_address(host)
            rdap_url = f"https://rdap.org/ip/{host}"
        except ValueError:
            rdap_url = f"https://rdap.org/domain/{host}"
        payload = await fetch_json(rdap_url, timeout_seconds=timeout_seconds)
    except Exception as exc:
        return result_error(
            tool="whois_lookup",
            target=host,
            message="WHOIS command unavailable or failed, and RDAP lookup failed.",
            error=str(exc),
            started_at=started_at,
            started_monotonic=started_monotonic,
        )

    return result_ok(
        tool="whois_lookup",
        target=host,
        message="RDAP lookup completed.",
        data={
            "handle": payload.get("handle"),
            "name": payload.get("name"),
            "entities": payload.get("entities", []),
            "nameservers": payload.get("nameservers", []),
            "events": payload.get("events", []),
        },
        started_at=started_at,
        started_monotonic=started_monotonic,
    )
