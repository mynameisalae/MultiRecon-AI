from __future__ import annotations

import asyncio
import ipaddress
from typing import Any

from multiRecon.agents.base import BaseAgent
from multiRecon.state import MissionState, ToolResult
from multiRecon.tools.passive import (
    censys_query,
    google_dork,
    shodan_search,
    theharvester_run,
    whois_lookup,
)
from multiRecon.utils.scope import target_to_host


class OSINTAgent(BaseAgent):
    name = "osint"

    async def run(self, state: MissionState) -> MissionState:
        target = target_to_host(state["target"])
        shodan_query = self._build_shodan_query(target)
        dork_query = f'site:{target} (filetype:pdf OR filetype:xls OR filetype:docx OR intitle:"index of")'

        tasks = [
            self.call_tool(
                "shodan_search",
                shodan_query,
                lambda: shodan_search(
                    shodan_query,
                    api_key=self.settings.shodan_api_key,
                    timeout_seconds=self.settings.tool_timeout_seconds,
                ),
            ),
            self.call_tool(
                "whois_lookup",
                target,
                lambda: whois_lookup(target, timeout_seconds=self.settings.tool_timeout_seconds),
            ),
            self.call_tool(
                "theharvester_run",
                target,
                lambda: theharvester_run(target, timeout_seconds=self.settings.tool_timeout_seconds),
            ),
            self.call_tool(
                "censys_query",
                target,
                lambda: censys_query(
                    target,
                    api_id=self.settings.censys_api_id,
                    api_secret=self.settings.censys_api_secret,
                    timeout_seconds=self.settings.tool_timeout_seconds,
                ),
            ),
            self.call_tool(
                "google_dork",
                target,
                lambda: google_dork(
                    dork_query,
                    api_key=self.settings.serpapi_api_key,
                    timeout_seconds=self.settings.tool_timeout_seconds,
                ),
            ),
        ]
        results = await asyncio.gather(*tasks)
        state["osint_findings"] = self._aggregate(results)
        state["completed_agents"].append(self.name)
        return state

    @staticmethod
    def _build_shodan_query(target: str) -> str:
        try:
            ipaddress.ip_address(target)
            return f"ip:{target}"
        except ValueError:
            return f"hostname:{target}"

    @staticmethod
    def _aggregate(results: list[ToolResult]) -> dict[str, Any]:
        ips: set[str] = set()
        emails: set[str] = set()
        employees: set[str] = set()
        technologies: set[str] = set()
        exposed_services: list[dict[str, Any]] = []
        leaks: list[dict[str, Any]] = []
        cves: set[str] = set()
        tool_results = {result.get("tool", f"tool_{idx}"): result for idx, result in enumerate(results)}

        for result in results:
            data = result.get("data", {})
            ips.update(str(value) for value in data.get("ips", []) if value)
            emails.update(str(value) for value in data.get("emails", []) if value)
            technologies.update(str(value) for value in data.get("technologies", []) if value)
            cves.update(str(value) for value in data.get("cves", []) if value)
            for service in data.get("services", []):
                if isinstance(service, dict):
                    exposed_services.append(service)
            for item in data.get("results", []):
                if isinstance(item, dict):
                    leaks.append(item)
            for entity in data.get("entities", []):
                if isinstance(entity, dict) and entity.get("handle"):
                    employees.add(str(entity["handle"]))

        return {
            "ips": sorted(ips),
            "emails": sorted(emails),
            "employees": sorted(employees),
            "technologies": sorted(technologies),
            "exposed_services": exposed_services,
            "leaks": leaks,
            "cves": sorted(cves),
            "tool_results": tool_results,
        }
