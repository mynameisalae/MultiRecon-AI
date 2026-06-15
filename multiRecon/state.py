from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Literal, NotRequired, TypedDict


MissionType = Literal["passive", "active", "full"]
ToolStatus = Literal["ok", "error", "skipped"]
RiskLevel = Literal["info", "low", "medium", "high", "critical"]


class ToolResult(TypedDict, total=False):
    status: ToolStatus
    tool: str
    target: str
    message: str
    data: dict[str, Any]
    raw: str
    error: str
    exit_code: int | None
    started_at: str
    ended_at: str
    duration_ms: int


class CorrelationFinding(TypedDict, total=False):
    risk: RiskLevel
    title: str
    evidence: list[str]
    recommendation: str


class MissionState(TypedDict):
    target: str
    scope: list[str]
    mission_type: MissionType
    output_formats: list[str]
    osint_findings: dict[str, Any]
    dns_findings: dict[str, Any]
    scanner_findings: dict[str, Any]
    correlations: list[CorrelationFinding]
    report_paths: dict[str, str]
    current_phase: str
    errors: list[str]
    completed_agents: list[str]
    started_at: str
    metadata: dict[str, Any]
    ended_at: NotRequired[str]


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def new_mission_state(
    *,
    target: str,
    scope: list[str],
    mission_type: MissionType,
    output_formats: list[str],
    metadata: dict[str, Any] | None = None,
) -> MissionState:
    return {
        "target": target,
        "scope": scope,
        "mission_type": mission_type,
        "output_formats": output_formats,
        "osint_findings": {},
        "dns_findings": {},
        "scanner_findings": {},
        "correlations": [],
        "report_paths": {},
        "current_phase": "initialized",
        "errors": [],
        "completed_agents": [],
        "started_at": utc_now(),
        "metadata": metadata or {},
    }
