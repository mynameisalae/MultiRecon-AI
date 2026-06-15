from __future__ import annotations

import re

from multiRecon.state import ToolResult
from multiRecon.tools.common import result_error, result_ok, result_skipped, start_timer
from multiRecon.tools.decorators import tool
from multiRecon.utils.scope import target_to_host
from multiRecon.utils.subprocess import command_exists, run_command


EMAIL_PATTERN = re.compile(r"[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}", re.IGNORECASE)


def _parse_harvester_output(raw: str, domain: str) -> dict[str, object]:
    emails = sorted(set(EMAIL_PATTERN.findall(raw)))
    subdomains = set()
    for token in re.split(r"\s+", raw):
        cleaned = token.strip(" ,;()[]{}<>\"'").lower()
        if cleaned.endswith("." + domain) or cleaned == domain:
            subdomains.add(cleaned)
    return {"emails": emails, "subdomains": sorted(subdomains)}


@tool(name="theharvester_run", description="Run theHarvester passive OSINT collection.")
async def theharvester_run(
    target: str,
    *,
    limit: int = 100,
    timeout_seconds: int = 120,
) -> ToolResult:
    started_at, started_monotonic = start_timer()
    domain = target_to_host(target)
    binary = "theHarvester" if command_exists("theHarvester") else None
    if binary is None and command_exists("theHarvester.py"):
        binary = "theHarvester.py"
    if binary is None:
        return result_skipped(
            tool="theharvester_run",
            target=domain,
            message="theHarvester is not installed.",
            started_at=started_at,
            started_monotonic=started_monotonic,
        )
    command = await run_command(
        [binary, "-d", domain, "-b", "all", "-l", str(limit)],
        timeout_seconds=timeout_seconds,
    )
    if command.timed_out:
        return result_error(
            tool="theharvester_run",
            target=domain,
            message="theHarvester timed out.",
            error=command.stderr or "timeout",
            raw=command.stdout,
            exit_code=command.exit_code,
            started_at=started_at,
            started_monotonic=started_monotonic,
        )
    if command.exit_code not in (0, None):
        return result_error(
            tool="theharvester_run",
            target=domain,
            message="theHarvester failed.",
            error=command.stderr or command.stdout,
            raw=command.stdout,
            exit_code=command.exit_code,
            started_at=started_at,
            started_monotonic=started_monotonic,
        )
    return result_ok(
        tool="theharvester_run",
        target=domain,
        message="theHarvester completed.",
        data=_parse_harvester_output(command.stdout, domain),
        raw=command.stdout,
        exit_code=command.exit_code,
        started_at=started_at,
        started_monotonic=started_monotonic,
    )
