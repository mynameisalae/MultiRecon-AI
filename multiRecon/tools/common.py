from __future__ import annotations

import asyncio
import json
import time
import urllib.error
import urllib.request
from collections.abc import Mapping
from typing import Any

from multiRecon.state import ToolResult, utc_now
from multiRecon.utils.scope import ScopeValidationError, ScopeValidator


def _duration_ms(started_monotonic: float | None) -> int:
    if started_monotonic is None:
        return 0
    return int((time.perf_counter() - started_monotonic) * 1000)


def result_ok(
    *,
    tool: str,
    target: str,
    message: str,
    data: dict[str, Any] | None = None,
    raw: str | None = None,
    exit_code: int | None = None,
    started_at: str | None = None,
    started_monotonic: float | None = None,
) -> ToolResult:
    result: ToolResult = {
        "status": "ok",
        "tool": tool,
        "target": target,
        "message": message,
        "data": data or {},
        "ended_at": utc_now(),
        "duration_ms": _duration_ms(started_monotonic),
    }
    if raw is not None:
        result["raw"] = raw
    if exit_code is not None:
        result["exit_code"] = exit_code
    if started_at is not None:
        result["started_at"] = started_at
    return result


def result_skipped(
    *,
    tool: str,
    target: str,
    message: str,
    data: dict[str, Any] | None = None,
    started_at: str | None = None,
    started_monotonic: float | None = None,
) -> ToolResult:
    return {
        "status": "skipped",
        "tool": tool,
        "target": target,
        "message": message,
        "data": data or {},
        "started_at": started_at or utc_now(),
        "ended_at": utc_now(),
        "duration_ms": _duration_ms(started_monotonic),
    }


def result_error(
    *,
    tool: str,
    target: str,
    message: str,
    error: str,
    data: dict[str, Any] | None = None,
    raw: str | None = None,
    exit_code: int | None = None,
    started_at: str | None = None,
    started_monotonic: float | None = None,
) -> ToolResult:
    result: ToolResult = {
        "status": "error",
        "tool": tool,
        "target": target,
        "message": message,
        "error": error,
        "data": data or {},
        "ended_at": utc_now(),
        "duration_ms": _duration_ms(started_monotonic),
    }
    if raw is not None:
        result["raw"] = raw
    if exit_code is not None:
        result["exit_code"] = exit_code
    if started_at is not None:
        result["started_at"] = started_at
    return result


def start_timer() -> tuple[str, float]:
    return utc_now(), time.perf_counter()


def validate_scope_or_error(
    *,
    tool: str,
    target: str,
    scope: list[str],
    started_at: str,
    started_monotonic: float,
) -> ToolResult | None:
    try:
        ScopeValidator(scope).require(target)
    except ScopeValidationError as exc:
        return result_error(
            tool=tool,
            target=target,
            message="Scope validation failed.",
            error=str(exc),
            started_at=started_at,
            started_monotonic=started_monotonic,
        )
    return None


def _request_json(
    url: str,
    *,
    method: str,
    headers: Mapping[str, str] | None,
    payload: dict[str, Any] | None,
    timeout_seconds: int,
) -> dict[str, Any]:
    body = None if payload is None else json.dumps(payload).encode("utf-8")
    request_headers = {"Accept": "application/json", **(dict(headers or {}))}
    if body is not None:
        request_headers.setdefault("Content-Type", "application/json")
    request = urllib.request.Request(
        url,
        data=body,
        headers=request_headers,
        method=method,
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout_seconds) as response:
            raw = response.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {exc.code}: {detail[:500]}") from exc
    return json.loads(raw or "{}")


async def fetch_json(
    url: str,
    *,
    method: str = "GET",
    headers: Mapping[str, str] | None = None,
    payload: dict[str, Any] | None = None,
    timeout_seconds: int = 20,
) -> dict[str, Any]:
    return await asyncio.to_thread(
        _request_json,
        url,
        method=method,
        headers=headers,
        payload=payload,
        timeout_seconds=timeout_seconds,
    )
