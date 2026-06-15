from __future__ import annotations

from multiRecon.state import ToolResult
from multiRecon.tools.common import result_error, result_ok, result_skipped, start_timer
from multiRecon.tools.decorators import tool
from multiRecon.utils.scope import target_to_host
from multiRecon.utils.subprocess import command_exists, run_command


@tool(name="amass_passive", description="Run Amass passive DNS enumeration.")
async def amass_passive(target: str, *, timeout_seconds: int = 180) -> ToolResult:
    started_at, started_monotonic = start_timer()
    domain = target_to_host(target)
    if not command_exists("amass"):
        return result_skipped(
            tool="amass_passive",
            target=domain,
            message="amass is not installed.",
            started_at=started_at,
            started_monotonic=started_monotonic,
        )
    command = await run_command(
        ["amass", "enum", "-passive", "-d", domain, "-o", "-"],
        timeout_seconds=timeout_seconds,
    )
    if command.timed_out:
        return result_error(
            tool="amass_passive",
            target=domain,
            message="amass timed out.",
            error=command.stderr or "timeout",
            raw=command.stdout,
            exit_code=command.exit_code,
            started_at=started_at,
            started_monotonic=started_monotonic,
        )
    if command.exit_code not in (0, None):
        return result_error(
            tool="amass_passive",
            target=domain,
            message="amass failed.",
            error=command.stderr or command.stdout,
            raw=command.stdout,
            exit_code=command.exit_code,
            started_at=started_at,
            started_monotonic=started_monotonic,
        )
    subdomains = sorted(
        {
            line.strip().lower()
            for line in command.stdout.splitlines()
            if line.strip().lower().endswith("." + domain)
        }
    )
    return result_ok(
        tool="amass_passive",
        target=domain,
        message=f"amass returned {len(subdomains)} subdomains.",
        data={"subdomains": subdomains},
        raw=command.stdout,
        exit_code=command.exit_code,
        started_at=started_at,
        started_monotonic=started_monotonic,
    )
