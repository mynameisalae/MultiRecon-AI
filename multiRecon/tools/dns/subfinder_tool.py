from __future__ import annotations

import json

from multiRecon.state import ToolResult
from multiRecon.tools.common import result_error, result_ok, result_skipped, start_timer
from multiRecon.tools.decorators import tool
from multiRecon.utils.scope import target_to_host
from multiRecon.utils.subprocess import command_exists, run_command


@tool(name="subfinder_run", description="Run subfinder passive subdomain enumeration.")
async def subfinder_run(target: str, *, timeout_seconds: int = 120) -> ToolResult:
    started_at, started_monotonic = start_timer()
    domain = target_to_host(target)
    if not command_exists("subfinder"):
        return result_skipped(
            tool="subfinder_run",
            target=domain,
            message="subfinder is not installed.",
            started_at=started_at,
            started_monotonic=started_monotonic,
        )
    command = await run_command(
        ["subfinder", "-d", domain, "-silent", "-json"],
        timeout_seconds=timeout_seconds,
    )
    if command.timed_out:
        return result_error(
            tool="subfinder_run",
            target=domain,
            message="subfinder timed out.",
            error=command.stderr or "timeout",
            raw=command.stdout,
            exit_code=command.exit_code,
            started_at=started_at,
            started_monotonic=started_monotonic,
        )
    if command.exit_code not in (0, None):
        return result_error(
            tool="subfinder_run",
            target=domain,
            message="subfinder failed.",
            error=command.stderr or command.stdout,
            raw=command.stdout,
            exit_code=command.exit_code,
            started_at=started_at,
            started_monotonic=started_monotonic,
        )
    subdomains: set[str] = set()
    for line in command.stdout.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            payload = json.loads(line)
            value = payload.get("host") or payload.get("input")
        except json.JSONDecodeError:
            value = line
        if value:
            subdomains.add(str(value).lower())
    return result_ok(
        tool="subfinder_run",
        target=domain,
        message=f"subfinder returned {len(subdomains)} subdomains.",
        data={"subdomains": sorted(subdomains)},
        raw=command.stdout,
        exit_code=command.exit_code,
        started_at=started_at,
        started_monotonic=started_monotonic,
    )
