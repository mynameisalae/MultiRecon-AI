from __future__ import annotations

import re
from pathlib import Path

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


STATUS_PATTERN = re.compile(r"Status:\s*(\d+)")


def _parse_gobuster(raw: str) -> list[dict[str, object]]:
    findings: list[dict[str, object]] = []
    for line in raw.splitlines():
        stripped = line.strip()
        if not stripped or not stripped.startswith("/"):
            continue
        match = STATUS_PATTERN.search(stripped)
        findings.append(
            {
                "path": stripped.split()[0],
                "status": int(match.group(1)) if match else None,
                "raw": stripped,
            }
        )
    return findings


@tool(name="gobuster_run", description="Run Gobuster directory enumeration on an authorized web target.")
async def gobuster_run(
    target: str,
    *,
    scope: list[str],
    wordlist: Path | None,
    timeout_seconds: int = 300,
) -> ToolResult:
    started_at, started_monotonic = start_timer()
    host = target_to_host(target)
    scope_error = validate_scope_or_error(
        tool="gobuster_run",
        target=host,
        scope=scope,
        started_at=started_at,
        started_monotonic=started_monotonic,
    )
    if scope_error:
        return scope_error
    if wordlist is None or not wordlist.exists():
        return result_skipped(
            tool="gobuster_run",
            target=host,
            message="Gobuster wordlist is not configured.",
            started_at=started_at,
            started_monotonic=started_monotonic,
        )
    if not command_exists("gobuster"):
        return result_skipped(
            tool="gobuster_run",
            target=host,
            message="gobuster is not installed.",
            started_at=started_at,
            started_monotonic=started_monotonic,
        )
    url = target if target.startswith(("http://", "https://")) else f"http://{host}"
    command = await run_command(
        ["gobuster", "dir", "-u", url, "-w", str(wordlist), "-q", "--no-error"],
        timeout_seconds=timeout_seconds,
    )
    if command.timed_out:
        return result_error(
            tool="gobuster_run",
            target=url,
            message="gobuster timed out.",
            error=command.stderr or "timeout",
            raw=command.stdout,
            exit_code=command.exit_code,
            started_at=started_at,
            started_monotonic=started_monotonic,
        )
    if command.exit_code not in (0, None):
        return result_error(
            tool="gobuster_run",
            target=url,
            message="gobuster failed.",
            error=command.stderr or command.stdout,
            raw=command.stdout,
            exit_code=command.exit_code,
            started_at=started_at,
            started_monotonic=started_monotonic,
        )
    findings = _parse_gobuster(command.stdout)
    return result_ok(
        tool="gobuster_run",
        target=url,
        message=f"gobuster returned {len(findings)} paths.",
        data={"paths": findings},
        raw=command.stdout,
        exit_code=command.exit_code,
        started_at=started_at,
        started_monotonic=started_monotonic,
    )
