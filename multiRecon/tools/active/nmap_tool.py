from __future__ import annotations

import xml.etree.ElementTree as ET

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


def _parse_nmap_xml(raw: str) -> list[dict[str, object]]:
    ports: list[dict[str, object]] = []
    root = ET.fromstring(raw)
    for host in root.findall("host"):
        address_node = host.find("address")
        address = address_node.get("addr") if address_node is not None else None
        for port in host.findall(".//port"):
            state_node = port.find("state")
            if state_node is None or state_node.get("state") != "open":
                continue
            service_node = port.find("service")
            ports.append(
                {
                    "host": address,
                    "port": int(port.get("portid", "0")),
                    "protocol": port.get("protocol"),
                    "service": service_node.get("name") if service_node is not None else None,
                    "product": service_node.get("product") if service_node is not None else None,
                    "version": service_node.get("version") if service_node is not None else None,
                }
            )
    return ports


@tool(name="nmap_scan", description="Scan ports and services on an authorized target.")
async def nmap_scan(
    target: str,
    *,
    scope: list[str],
    ports: str = "1-1024",
    timeout_seconds: int = 300,
) -> ToolResult:
    started_at, started_monotonic = start_timer()
    host = target_to_host(target)
    scope_error = validate_scope_or_error(
        tool="nmap_scan",
        target=host,
        scope=scope,
        started_at=started_at,
        started_monotonic=started_monotonic,
    )
    if scope_error:
        return scope_error
    if not command_exists("nmap"):
        return result_skipped(
            tool="nmap_scan",
            target=host,
            message="nmap is not installed.",
            started_at=started_at,
            started_monotonic=started_monotonic,
        )
    command = await run_command(
        ["nmap", "-sV", "-oX", "-", "-p", ports, host],
        timeout_seconds=timeout_seconds,
    )
    if command.timed_out:
        return result_error(
            tool="nmap_scan",
            target=host,
            message="nmap timed out.",
            error=command.stderr or "timeout",
            raw=command.stdout,
            exit_code=command.exit_code,
            started_at=started_at,
            started_monotonic=started_monotonic,
        )
    if command.exit_code not in (0, None):
        return result_error(
            tool="nmap_scan",
            target=host,
            message="nmap failed.",
            error=command.stderr or command.stdout,
            raw=command.stdout,
            exit_code=command.exit_code,
            started_at=started_at,
            started_monotonic=started_monotonic,
        )
    try:
        open_ports = _parse_nmap_xml(command.stdout)
    except ET.ParseError:
        open_ports = []
    return result_ok(
        tool="nmap_scan",
        target=host,
        message=f"nmap found {len(open_ports)} open ports.",
        data={"open_ports": open_ports},
        raw=command.stdout,
        exit_code=command.exit_code,
        started_at=started_at,
        started_monotonic=started_monotonic,
    )
