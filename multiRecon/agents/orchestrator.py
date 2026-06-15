from __future__ import annotations

import asyncio
import logging
from pathlib import Path
from typing import Iterable

from multiRecon.agents.dns_agent import DNSAgent
from multiRecon.agents.osint_agent import OSINTAgent
from multiRecon.agents.reporter_agent import ReporterAgent
from multiRecon.agents.scanner_agent import ScannerAgent
from multiRecon.config.models import get_model_id
from multiRecon.config.settings import Settings
from multiRecon.state import CorrelationFinding, MissionState, MissionType, new_mission_state, utc_now
from multiRecon.utils.scope import ScopeValidator


class AuthorizationError(PermissionError):
    pass


class Orchestrator:
    def __init__(
        self,
        *,
        settings: Settings,
        logger: logging.Logger,
        output_dir: Path,
    ) -> None:
        self.settings = settings
        self.logger = logger
        self.output_dir = output_dir

    async def run(
        self,
        *,
        target: str,
        scope: Iterable[str],
        mission_type: MissionType,
        output_formats: list[str],
        confirm_authorized: bool = False,
        ports: str | None = None,
        enable_masscan: bool = False,
    ) -> MissionState:
        scope_list = [item.strip() for item in scope if item.strip()]
        ScopeValidator(scope_list)
        if mission_type in {"active", "full"} and not (
            confirm_authorized or self.settings.assume_authorized
        ):
            raise AuthorizationError(
                "Active/full missions require --confirm-authorized or "
                "MULTIRECON_ASSUME_AUTHORIZED=true."
            )

        state = new_mission_state(
            target=target,
            scope=scope_list,
            mission_type=mission_type,
            output_formats=output_formats,
            metadata={
                "profile": self.settings.profile,
                "ports": ports or self.settings.default_ports,
                "authorization_confirmed": confirm_authorized or self.settings.assume_authorized,
                "enable_masscan": enable_masscan,
                "models": {
                    "orchestrator": get_model_id("orchestrator", self.settings.profile),  # type: ignore[arg-type]
                    "osint": get_model_id("osint", self.settings.profile),  # type: ignore[arg-type]
                    "dns": get_model_id("dns", self.settings.profile),  # type: ignore[arg-type]
                    "scanner": get_model_id("scanner", self.settings.profile),  # type: ignore[arg-type]
                    "correlator": get_model_id("correlator", self.settings.profile),  # type: ignore[arg-type]
                    "reporter": get_model_id("reporter", self.settings.profile),  # type: ignore[arg-type]
                },
            },
        )
        self.logger.info("mission_start", extra={"agent": "orchestrator", "target": target, "status": "started"})

        try:
            if mission_type in {"passive", "full"}:
                state["current_phase"] = "passive_recon"
                await self._run_passive_agents(state)

            if mission_type in {"active", "full"}:
                state["current_phase"] = "active_recon"
                await self._run_agent(ScannerAgent(settings=self.settings, logger=self.logger), state)

            state["current_phase"] = "correlation"
            state["correlations"] = self._correlate(state)

            state["current_phase"] = "reporting"
            await self._run_agent(
                ReporterAgent(
                    settings=self.settings,
                    logger=self.logger,
                    output_dir=self.output_dir,
                ),
                state,
            )
            state["current_phase"] = "completed"
        finally:
            state["ended_at"] = utc_now()
            self.logger.info(
                "mission_end",
                extra={"agent": "orchestrator", "target": target, "status": state["current_phase"]},
            )
        return state

    async def _run_passive_agents(self, state: MissionState) -> None:
        agents = [
            OSINTAgent(settings=self.settings, logger=self.logger),
            DNSAgent(settings=self.settings, logger=self.logger),
        ]
        await asyncio.gather(*(self._run_agent(agent, state) for agent in agents))

    async def _run_agent(self, agent, state: MissionState) -> None:
        try:
            await asyncio.wait_for(agent.run(state), timeout=self.settings.agent_timeout_seconds)
        except Exception as exc:
            message = f"{agent.name} failed: {exc}"
            state["errors"].append(message)
            self.logger.exception(
                message,
                extra={"agent": agent.name, "target": state["target"], "status": "error"},
            )

    def _correlate(self, state: MissionState) -> list[CorrelationFinding]:
        findings: list[CorrelationFinding] = []

        for misconfig in state.get("dns_findings", {}).get("misconfigs", []):
            findings.append(
                {
                    "risk": "low",
                    "title": "DNS/mail configuration gap",
                    "evidence": [str(misconfig)],
                    "recommendation": "Validate DNS mail controls before phishing or email-security testing.",
                }
            )

        for cve in state.get("osint_findings", {}).get("cves", []):
            findings.append(
                {
                    "risk": "medium",
                    "title": f"Public exposure references {cve}",
                    "evidence": [f"Shodan/Censys data referenced {cve}."],
                    "recommendation": "Confirm affected service versions during vulnerability validation.",
                }
            )

        for port in state.get("scanner_findings", {}).get("open_ports", []):
            service = port.get("service") or "unknown"
            port_id = port.get("port")
            risk = "medium" if port_id in {21, 23, 445, 3389, 5900} else "info"
            findings.append(
                {
                    "risk": risk,  # type: ignore[typeddict-item]
                    "title": f"Open {service} service on port {port_id}",
                    "evidence": [str(port)],
                    "recommendation": "Validate exposure, access controls, and service version posture.",
                }
            )

        if state["errors"]:
            findings.append(
                {
                    "risk": "info",
                    "title": "Mission completed with agent/tool errors",
                    "evidence": state["errors"],
                    "recommendation": "Review skipped and errored tools before relying on coverage.",
                }
            )

        if not findings:
            findings.append(
                {
                    "risk": "info",
                    "title": "No correlated risks identified",
                    "evidence": ["No high-signal correlation was produced from available data."],
                    "recommendation": "Review raw tool outputs and run active mode where authorized.",
                }
            )
        return findings
