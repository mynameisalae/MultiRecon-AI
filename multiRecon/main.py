from __future__ import annotations

import argparse
import asyncio
import sys
from pathlib import Path
from typing import Sequence

from multiRecon import __version__
from multiRecon.agents import AuthorizationError, Orchestrator
from multiRecon.config.settings import Settings
from multiRecon.state import MissionType
from multiRecon.utils.logging import configure_logging
from multiRecon.utils.scope import ScopeValidationError


MODE_ALIASES: dict[str, MissionType] = {
    "passive": "passive",
    "passif": "passive",
    "active": "active",
    "actif": "active",
    "full": "full",
    "complet": "full",
}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="multiRecon.py",
        description="MultiRecon AI - multi-agent reconnaissance automation for authorized engagements.",
    )
    parser.add_argument("--target", required=True, help="Target domain, IP, URL, or CIDR.")
    parser.add_argument(
        "--scope",
        action="append",
        help="Authorized scope entry. Repeat or comma-separate. Defaults to --target.",
    )
    parser.add_argument(
        "--mode",
        choices=sorted(MODE_ALIASES),
        default="passive",
        help="Recon mode: passive, active, or full.",
    )
    parser.add_argument(
        "--format",
        dest="formats",
        action="append",
        choices=["md", "json", "pdf"],
        help="Additional report format. Repeat for multiple. JSON is always generated.",
    )
    parser.add_argument("--output-dir", default=None, help="Directory for report artifacts.")
    parser.add_argument("--profile", choices=["test", "prod"], default=None, help="LLM model profile metadata.")
    parser.add_argument("--ports", default=None, help="Port range for active scans. Default: 1-1024.")
    parser.add_argument("--wordlist", default=None, help="Wordlist path for Gobuster.")
    parser.add_argument("--max-scan-targets", type=int, default=None, help="Maximum active targets selected.")
    parser.add_argument("--tool-timeout", type=int, default=None, help="Timeout per tool in seconds.")
    parser.add_argument("--agent-timeout", type=int, default=None, help="Timeout per agent in seconds.")
    parser.add_argument("--retries", type=int, default=None, help="Retry attempts for tool exceptions.")
    parser.add_argument("--enable-masscan", action="store_true", help="Enable optional Masscan execution.")
    parser.add_argument(
        "--confirm-authorized",
        action="store_true",
        help="Confirm written authorization for active/full reconnaissance.",
    )
    parser.add_argument("--log-file", default=None, help="Optional JSON log file path.")
    parser.add_argument("--verbose", action="store_true", help="Enable debug logs.")
    parser.add_argument("--version", action="version", version=f"MultiRecon AI {__version__}")
    return parser


def sync_main(argv: Sequence[str] | None = None) -> int:
    return asyncio.run(async_main(argv))


async def async_main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    mission_type = MODE_ALIASES[args.mode]
    formats = _resolve_formats(args.formats)
    scope = _parse_scope(args.scope, default=args.target)
    output_dir = Path(args.output_dir) if args.output_dir else None
    wordlist = Path(args.wordlist) if args.wordlist else None
    log_file = Path(args.log_file) if args.log_file else None

    settings = Settings.from_env(
        profile=args.profile,
        output_dir=output_dir,
        tool_timeout_seconds=args.tool_timeout,
        agent_timeout_seconds=args.agent_timeout,
        retry_attempts=args.retries,
        wordlist=wordlist,
        max_scan_targets=args.max_scan_targets,
        default_ports=args.ports,
    )
    logger = configure_logging(verbose=args.verbose, log_file=log_file)
    orchestrator = Orchestrator(
        settings=settings,
        logger=logger,
        output_dir=settings.output_dir,
    )

    try:
        state = await orchestrator.run(
            target=args.target,
            scope=scope,
            mission_type=mission_type,
            output_formats=formats,
            confirm_authorized=args.confirm_authorized,
            ports=args.ports,
            enable_masscan=args.enable_masscan,
        )
    except (AuthorizationError, ScopeValidationError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        print("Interrupted.", file=sys.stderr)
        return 130
    except Exception as exc:
        print(f"Unhandled error: {exc}", file=sys.stderr)
        return 1

    print(f"Mission completed: {state['target']} ({state['mission_type']})")
    print(f"Completed agents: {', '.join(state['completed_agents']) or 'none'}")
    print(f"Correlated findings: {len(state['correlations'])}")
    if state["errors"]:
        print(f"Errors: {len(state['errors'])}")
    print("Reports:")
    for report_format, path in sorted(state["report_paths"].items()):
        print(f"  {report_format}: {Path(path).resolve()}")
    return 0


def _parse_scope(values: list[str] | None, *, default: str) -> list[str]:
    if not values:
        return [default]
    parsed: list[str] = []
    for value in values:
        parsed.extend(item.strip() for item in value.split(",") if item.strip())
    return parsed or [default]


def _resolve_formats(values: list[str] | None) -> list[str]:
    formats = ["json"]
    for value in values or []:
        if value not in formats:
            formats.append(value)
    return formats
