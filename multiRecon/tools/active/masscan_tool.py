from __future__ import annotations

import json

from multiRecon.state import ToolResult
from multiRecon.tools.common import (
    result_error,
    result_ok,
    result_skipped,
    start_timer,
    validate_scope_or_error,
)
from multiRecon.tools.decorators import tool
from multiRecon.utils.scope import target_to_host
from multiRecon.utils.subprocess import command_exists, run_command


@tool(name="masscan_run", description="Run Masscan against an authorized IP or range.")
async def masscan_run(
    target: str,
    *,
    scope: list[str],
    ports: str = "1-1024",
    rate: int = 1000,
    timeout_seconds: int = 300,
) -> ToolResult:
    started_at, started_monotonic = start_timer()
    host = target_to_host(target)
    scope_error = validate_scope_or_error(
        tool="masscan_run",
        target=host,
        scope=scope,
        started_at=started_at,
        started_monotonic=started_monotonic,
    )
    if scope_error:
        return scope_error
    if not command_exists("masscan"):
        return result_skipped(
            tool="masscan_run",
            target=host,
            message="masscan is not installed.",
            started_at=started_at,
            started_monotonic=started_monotonic,
        )
    command = await run_command(
        ["masscan", host, "-p", ports, "--rate", str(rate), "-oJ", "-"],
        timeout_seconds=timeout_seconds,
    )
    if command.timed_out:
        return result_error(
            tool="masscan_run",
            target=host,
            message="masscan timed out.",
            error=command.stderr or "timeout",
            raw=command.stdout,
            exit_code=command.exit_code,
            started_at=started_at,
            started_monotonic=started_monotonic,
        )
    if command.exit_code not in (0, None):
        return result_error(
            tool="masscan_run",
            target=host,
            message="masscan failed.",
            error=command.stderr or command.stdout,
            raw=command.stdout,
            exit_code=command.exit_code,
            started_at=started_at,
            started_monotonic=started_monotonic,
        )
    try:
        findings = json.loads(command.stdout or "[]")
    except json.JSONDecodeError:
        findings = []
    return result_ok(
        tool="masscan_run",
        target=host,
        message=f"masscan returned {len(findings)} host entries.",
        data={"results": findings},
        raw=command.stdout,
        exit_code=command.exit_code,
        started_at=started_at,
        started_monotonic=started_monotonic,
    )
