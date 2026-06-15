from __future__ import annotations

import asyncio
import tempfile
import unittest
from contextlib import ExitStack
from pathlib import Path
from unittest.mock import patch

from multiRecon.agents import AuthorizationError, Orchestrator
from multiRecon.config.settings import Settings
from multiRecon.tools.common import result_ok, result_skipped
from multiRecon.utils.logging import configure_logging


def fake_tool(tool_name: str, data: dict | None = None):
    async def _fake(target: str, *args, **kwargs):
        if data is None:
            return result_skipped(tool=tool_name, target=target, message="test fixture")
        return result_ok(tool=tool_name, target=target, message="test fixture", data=data)

    return _fake


class OrchestratorTests(unittest.TestCase):
    def test_passive_orchestration_writes_report(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            settings = Settings(
                output_dir=Path(tmpdir),
                tool_timeout_seconds=1,
                agent_timeout_seconds=5,
            )
            logger = configure_logging(verbose=False)
            orchestrator = Orchestrator(settings=settings, logger=logger, output_dir=Path(tmpdir))
            patches = {
                "multiRecon.agents.osint_agent.shodan_search": fake_tool(
                    "shodan_search",
                    {"ips": ["203.0.113.10"], "technologies": ["nginx"]},
                ),
                "multiRecon.agents.osint_agent.whois_lookup": fake_tool("whois_lookup", {}),
                "multiRecon.agents.osint_agent.theharvester_run": fake_tool(
                    "theharvester_run",
                    {"emails": ["security@example.com"]},
                ),
                "multiRecon.agents.osint_agent.censys_query": fake_tool("censys_query", {}),
                "multiRecon.agents.osint_agent.google_dork": fake_tool("google_dork", {"results": []}),
                "multiRecon.agents.dns_agent.dns_query": fake_tool(
                    "dnspython_query",
                    {"records": {"A": ["203.0.113.10"]}, "misconfigs": []},
                ),
                "multiRecon.agents.dns_agent.certificate_transparency": fake_tool(
                    "certificate_transparency",
                    {"subdomains": ["www.example.com"]},
                ),
                "multiRecon.agents.dns_agent.subfinder_run": fake_tool("subfinder_run", {}),
                "multiRecon.agents.dns_agent.amass_passive": fake_tool("amass_passive", {}),
                "multiRecon.agents.dns_agent.dns_history_check": fake_tool("dns_history_check", {}),
            }
            with ExitStack() as stack:
                for target, replacement in patches.items():
                    stack.enter_context(patch(target, replacement))
                state = asyncio.run(
                    orchestrator.run(
                        target="example.com",
                        scope=["example.com", "203.0.113.10"],
                        mission_type="passive",
                        output_formats=["json"],
                    )
                )

            self.assertEqual(state["current_phase"], "completed")
            self.assertIn("osint", state["completed_agents"])
            self.assertIn("dns", state["completed_agents"])
            self.assertIn("json", state["report_paths"])
            self.assertTrue(Path(state["report_paths"]["json"]).exists())

    def test_active_requires_authorization_confirmation(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            settings = Settings(output_dir=Path(tmpdir))
            logger = configure_logging(verbose=False)
            orchestrator = Orchestrator(settings=settings, logger=logger, output_dir=Path(tmpdir))

            with self.assertRaises(AuthorizationError):
                asyncio.run(
                    orchestrator.run(
                        target="example.com",
                        scope=["example.com"],
                        mission_type="active",
                        output_formats=["json"],
                        confirm_authorized=False,
                    )
                )


if __name__ == "__main__":
    unittest.main()
