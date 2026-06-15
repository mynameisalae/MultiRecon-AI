from __future__ import annotations

from typing import Any

from multiRecon.agents.base import BaseAgent
from multiRecon.state import MissionState, ToolResult
from multiRecon.tools.active import gobuster_run, masscan_run, nikto_scan, nmap_scan
from multiRecon.tools.hexstrike_mcp import hexstrike_call
from multiRecon.utils.scope import ScopeValidator, target_to_host


class ScannerAgent(BaseAgent):
    name = "scanner"

    async def run(self, state: MissionState) -> MissionState:
        targets = self._select_targets(state)
        results: list[ToolResult] = []
        for target in targets:
            results.append(
                await self.call_tool(
                    "nmap_scan",
                    target,
                    lambda target=target: nmap_scan(
                        target,
                        scope=state["scope"],
                        ports=str(state["metadata"].get("ports", self.settings.default_ports)),
                        timeout_seconds=self.settings.tool_timeout_seconds,
                    ),
                )
            )
            results.append(
                await self.call_tool(
                    "nikto_scan",
                    target,
                    lambda target=target: nikto_scan(
                        target,
                        scope=state["scope"],
                        timeout_seconds=self.settings.tool_timeout_seconds,
                    ),
                )
            )
            results.append(
                await self.call_tool(
                    "gobuster_run",
                    target,
                    lambda target=target: gobuster_run(
                        target,
                        scope=state["scope"],
                        wordlist=self.settings.wordlist,
                        timeout_seconds=self.settings.tool_timeout_seconds,
                    ),
                )
            )

        if state["metadata"].get("enable_masscan"):
            results.append(
                await self.call_tool(
                    "masscan_run",
                    state["target"],
                    lambda: masscan_run(
                        state["target"],
                        scope=state["scope"],
                        ports=str(state["metadata"].get("ports", self.settings.default_ports)),
                        timeout_seconds=self.settings.tool_timeout_seconds,
                    ),
                )
            )

        if self.settings.hexstrike_mcp_url:
            results.append(
                await self.call_tool(
                    "hexstrike_mcp",
                    state["target"],
                    lambda: hexstrike_call(
                        "recon.scan",
                        target=state["target"],
                        parameters={"mode": state["mission_type"]},
                        base_url=self.settings.hexstrike_mcp_url,
                        api_key=self.settings.hexstrike_api_key,
                        timeout_seconds=self.settings.tool_timeout_seconds,
                    ),
                )
            )

        state["scanner_findings"] = self._aggregate(results)
        state["completed_agents"].append(self.name)
        return state

    def _select_targets(self, state: MissionState) -> list[str]:
        validator = ScopeValidator(state["scope"])
        candidates: list[str] = [state["target"]]
        candidates.extend(state.get("dns_findings", {}).get("subdomains", []))
        candidates.extend(state.get("osint_findings", {}).get("ips", []))

        selected: list[str] = []
        seen: set[str] = set()
        for candidate in candidates:
            host = target_to_host(str(candidate))
            if host in seen or not validator.contains(host):
                continue
            selected.append(host)
            seen.add(host)
            if len(selected) >= self.settings.max_scan_targets:
                break
        return selected

    @staticmethod
    def _aggregate(results: list[ToolResult]) -> dict[str, Any]:
        open_ports: list[dict[str, Any]] = []
        services: dict[str, list[dict[str, Any]]] = {}
        web_findings: list[dict[str, Any]] = []
        potential_vulns: list[dict[str, Any]] = []
        tool_results: dict[str, list[ToolResult]] = {}

        for result in results:
            tool = result.get("tool", "unknown")
            tool_results.setdefault(tool, []).append(result)
            data = result.get("data", {})
            for port in data.get("open_ports", []):
                if isinstance(port, dict):
                    open_ports.append(port)
                    service_name = str(port.get("service") or "unknown")
                    services.setdefault(service_name, []).append(port)
            if "web_findings" in data:
                web_findings.append({"target": result.get("target"), "findings": data["web_findings"]})
            for path in data.get("paths", []):
                if isinstance(path, dict):
                    web_findings.append({"target": result.get("target"), **path})
            for item in data.get("results", []):
                if isinstance(item, dict):
                    potential_vulns.append(item)

        return {
            "open_ports": open_ports,
            "services": services,
            "web_findings": web_findings,
            "potential_vulns": potential_vulns,
            "tool_results": tool_results,
        }
