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


@tool(name="nikto_scan", description="Run Nikto against an authorized web target.")
async def nikto_scan(
    target: str,
    *,
    scope: list[str],
    timeout_seconds: int = 300,
) -> ToolResult:
    started_at, started_monotonic = start_timer()
    host = target_to_host(target)
    scope_error = validate_scope_or_error(
        tool="nikto_scan",
        target=host,
        scope=scope,
        started_at=started_at,
        started_monotonic=started_monotonic,
    )
    if scope_error:
        return scope_error
    if not command_exists("nikto"):
        return result_skipped(
            tool="nikto_scan",
            target=host,
            message="nikto is not installed.",
            started_at=started_at,
            started_monotonic=started_monotonic,
        )
    command = await run_command(
        ["nikto", "-h", host, "-nointeractive", "-Format", "json", "-output", "-"],
        timeout_seconds=timeout_seconds,
    )
    if command.timed_out:
        return result_error(
            tool="nikto_scan",
            target=host,
            message="nikto timed out.",
            error=command.stderr or "timeout",
            raw=command.stdout,
            exit_code=command.exit_code,
            started_at=started_at,
            started_monotonic=started_monotonic,
        )
    if command.exit_code not in (0, None):
        return result_error(
            tool="nikto_scan",
            target=host,
            message="nikto failed.",
            error=command.stderr or command.stdout,
            raw=command.stdout,
            exit_code=command.exit_code,
            started_at=started_at,
            started_monotonic=started_monotonic,
        )
    try:
        findings = json.loads(command.stdout)
    except json.JSONDecodeError:
        findings = {"raw": command.stdout}
    return result_ok(
        tool="nikto_scan",
        target=host,
        message="nikto completed.",
        data={"web_findings": findings},
        raw=command.stdout,
        exit_code=command.exit_code,
        started_at=started_at,
        started_monotonic=started_monotonic,
    )
