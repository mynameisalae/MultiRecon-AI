from __future__ import annotations

import asyncio
from typing import Any

from multiRecon.agents.base import BaseAgent
from multiRecon.state import MissionState, ToolResult
from multiRecon.tools.dns import (
    amass_passive,
    certificate_transparency,
    dns_history_check,
    dns_query,
    subfinder_run,
)
from multiRecon.utils.scope import target_to_host


class DNSAgent(BaseAgent):
    name = "dns"

    async def run(self, state: MissionState) -> MissionState:
        target = target_to_host(state["target"])
        tasks = [
            self.call_tool(
                "dnspython_query",
                target,
                lambda: dns_query(target, timeout_seconds=self.settings.tool_timeout_seconds),
            ),
            self.call_tool(
                "certificate_transparency",
                target,
                lambda: certificate_transparency(
                    target,
                    timeout_seconds=self.settings.tool_timeout_seconds,
                ),
            ),
            self.call_tool(
                "subfinder_run",
                target,
                lambda: subfinder_run(target, timeout_seconds=self.settings.tool_timeout_seconds),
            ),
            self.call_tool(
                "amass_passive",
                target,
                lambda: amass_passive(target, timeout_seconds=self.settings.tool_timeout_seconds),
            ),
            self.call_tool(
                "dns_history_check",
                target,
                lambda: dns_history_check(
                    target,
                    api_key=self.settings.securitytrails_api_key,
                    timeout_seconds=self.settings.tool_timeout_seconds,
                ),
            ),
        ]
        results = await asyncio.gather(*tasks)
        state["dns_findings"] = self._aggregate(results)
        state["completed_agents"].append(self.name)
        return state

    @staticmethod
    def _aggregate(results: list[ToolResult]) -> dict[str, Any]:
        subdomains: set[str] = set()
        dns_records: dict[str, list[str]] = {}
        mail_config: dict[str, Any] = {}
        misconfigs: list[str] = []
        tool_results = {result.get("tool", f"tool_{idx}"): result for idx, result in enumerate(results)}

        for result in results:
            data = result.get("data", {})
            subdomains.update(str(value) for value in data.get("subdomains", []) if value)
            if "records" in data and isinstance(data["records"], dict):
                dns_records.update(data["records"])
            if "mail_config" in data and isinstance(data["mail_config"], dict):
                mail_config.update(data["mail_config"])
            misconfigs.extend(str(value) for value in data.get("misconfigs", []) if value)

        return {
            "subdomains": sorted(subdomains),
            "dns_records": dns_records,
            "mail_config": mail_config,
            "misconfigs": sorted(set(misconfigs)),
            "tool_results": tool_results,
        }
