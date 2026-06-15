from __future__ import annotations

import logging
import time
from collections.abc import Awaitable, Callable

from multiRecon.config.settings import Settings
from multiRecon.state import ToolResult
from multiRecon.tools.common import result_error
from multiRecon.utils.logging import log_agent_action
from multiRecon.utils.retry import retry_async


class BaseAgent:
    name = "base"

    def __init__(self, *, settings: Settings, logger: logging.Logger) -> None:
        self.settings = settings
        self.logger = logger

    async def call_tool(
        self,
        tool_name: str,
        target: str,
        operation: Callable[[], Awaitable[ToolResult]],
    ) -> ToolResult:
        started = time.perf_counter()
        self.logger.info(
            "tool_start",
            extra={"agent": self.name, "tool": tool_name, "target": target, "status": "started"},
        )
        try:
            result = await retry_async(
                operation,
                attempts=self.settings.retry_attempts,
                delay_seconds=self.settings.retry_delay_seconds,
            )
        except Exception as exc:
            result = result_error(
                tool=tool_name,
                target=target,
                message="Tool raised an unhandled exception.",
                error=str(exc),
            )
        duration_ms = int((time.perf_counter() - started) * 1000)
        log_agent_action(
            self.logger,
            agent=self.name,
            tool=tool_name,
            target=target,
            status=result.get("status", "unknown"),
            message=result.get("message", "tool_completed"),
            duration_ms=duration_ms,
        )
        return result
