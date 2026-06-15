from __future__ import annotations

import asyncio
import socket
from typing import Any

from multiRecon.state import ToolResult
from multiRecon.tools.common import result_error, result_ok, start_timer
from multiRecon.tools.decorators import tool
from multiRecon.utils.scope import target_to_host


RECORD_TYPES = ("A", "AAAA", "MX", "NS", "TXT", "CNAME")


def _query_with_dnspython(domain: str, timeout_seconds: int) -> dict[str, list[str]]:
    import dns.exception
    import dns.resolver

    resolver = dns.resolver.Resolver()
    resolver.lifetime = timeout_seconds
    resolver.timeout = min(timeout_seconds, 5)
    records: dict[str, list[str]] = {}
    for record_type in RECORD_TYPES:
        try:
            answers = resolver.resolve(domain, record_type)
        except (dns.resolver.NoAnswer, dns.resolver.NXDOMAIN, dns.exception.Timeout):
            continue
        records[record_type] = [answer.to_text().strip('"') for answer in answers]
    try:
        answers = resolver.resolve(f"_dmarc.{domain}", "TXT")
        records["DMARC"] = [answer.to_text().strip('"') for answer in answers]
    except (dns.resolver.NoAnswer, dns.resolver.NXDOMAIN, dns.exception.Timeout):
        records["DMARC"] = []
    return records


def _query_with_socket(domain: str) -> dict[str, list[str]]:
    records: dict[str, list[str]] = {"A": [], "AAAA": []}
    for family, record_type in ((socket.AF_INET, "A"), (socket.AF_INET6, "AAAA")):
        try:
            answers = socket.getaddrinfo(domain, None, family, socket.SOCK_STREAM)
        except socket.gaierror:
            continue
        for answer in answers:
            records[record_type].append(answer[4][0])
        records[record_type] = sorted(set(records[record_type]))
    return records


def _find_mail_misconfigs(records: dict[str, list[str]]) -> list[str]:
    misconfigs: list[str] = []
    txt = " ".join(records.get("TXT", [])).lower()
    dmarc = " ".join(records.get("DMARC", [])).lower()
    if not records.get("MX"):
        misconfigs.append("No MX records were observed.")
    if "v=spf1" not in txt:
        misconfigs.append("No SPF TXT record was observed.")
    if "v=dmarc1" not in dmarc:
        misconfigs.append("No DMARC TXT record was observed.")
    return misconfigs


def _mail_config_from_records(records: dict[str, list[str]]) -> dict[str, Any]:
    return {
        "mx": records.get("MX", []),
        "spf": [value for value in records.get("TXT", []) if "v=spf1" in value.lower()],
        "dmarc": records.get("DMARC", []),
    }


@tool(name="dnspython_query", description="Query common DNS record types.")
async def dns_query(target: str, *, timeout_seconds: int = 20) -> ToolResult:
    started_at, started_monotonic = start_timer()
    domain = target_to_host(target)
    try:
        try:
            records = await asyncio.to_thread(_query_with_dnspython, domain, timeout_seconds)
            resolver = "dnspython"
        except ModuleNotFoundError:
            records = await asyncio.to_thread(_query_with_socket, domain)
            resolver = "socket"
    except Exception as exc:
        return result_error(
            tool="dnspython_query",
            target=domain,
            message="DNS query failed.",
            error=str(exc),
            started_at=started_at,
            started_monotonic=started_monotonic,
        )

    mail_config: dict[str, Any] = _mail_config_from_records(records) if resolver == "dnspython" else {}
    misconfigs = _find_mail_misconfigs(records) if resolver == "dnspython" else []
    warnings = []
    if resolver == "socket":
        warnings.append("Mail records were not evaluated because dnspython is not installed.")
    return result_ok(
        tool="dnspython_query",
        target=domain,
        message=f"DNS query completed with {resolver}.",
        data={
            "resolver": resolver,
            "records": records,
            "mail_config": mail_config,
            "misconfigs": misconfigs,
            "warnings": warnings,
        },
        started_at=started_at,
        started_monotonic=started_monotonic,
    )
