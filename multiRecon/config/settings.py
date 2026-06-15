from __future__ import annotations

import os
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any


def _load_dotenv(path: Path) -> None:
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, value = stripped.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        os.environ.setdefault(key, value)


def _get_bool(name: str, default: bool = False) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _get_int(name: str, default: int) -> int:
    value = os.getenv(name)
    if value is None:
        return default
    try:
        return int(value)
    except ValueError:
        return default


@dataclass(frozen=True)
class Settings:
    openrouter_api_key: str | None = None
    openrouter_base_url: str = "https://openrouter.ai/api/v1"
    profile: str = "test"
    agent_timeout_seconds: int = 300
    tool_timeout_seconds: int = 120
    retry_attempts: int = 1
    retry_delay_seconds: float = 1.0
    output_dir: Path = Path("mission_outputs")
    shodan_api_key: str | None = None
    censys_api_id: str | None = None
    censys_api_secret: str | None = None
    serpapi_api_key: str | None = None
    securitytrails_api_key: str | None = None
    hexstrike_mcp_url: str | None = None
    hexstrike_api_key: str | None = None
    assume_authorized: bool = False
    max_scan_targets: int = 5
    wordlist: Path | None = None
    default_ports: str = "1-1024"

    @classmethod
    def from_env(
        cls,
        *,
        env_file: str | Path = ".env",
        **overrides: Any,
    ) -> "Settings":
        _load_dotenv(Path(env_file))
        settings = cls(
            openrouter_api_key=os.getenv("OPENROUTER_API_KEY") or None,
            openrouter_base_url=os.getenv(
                "OPENROUTER_BASE_URL",
                "https://openrouter.ai/api/v1",
            ),
            profile=os.getenv("MULTIRECON_PROFILE", "test"),
            agent_timeout_seconds=_get_int("MULTIRECON_AGENT_TIMEOUT", 300),
            tool_timeout_seconds=_get_int("MULTIRECON_TOOL_TIMEOUT", 120),
            retry_attempts=_get_int("MULTIRECON_RETRY_ATTEMPTS", 1),
            retry_delay_seconds=float(os.getenv("MULTIRECON_RETRY_DELAY", "1.0")),
            output_dir=Path(os.getenv("MULTIRECON_OUTPUT_DIR", "mission_outputs")),
            shodan_api_key=os.getenv("SHODAN_API_KEY") or None,
            censys_api_id=os.getenv("CENSYS_API_ID") or None,
            censys_api_secret=os.getenv("CENSYS_API_SECRET") or None,
            serpapi_api_key=os.getenv("SERPAPI_API_KEY") or None,
            securitytrails_api_key=os.getenv("SECURITYTRAILS_API_KEY") or None,
            hexstrike_mcp_url=os.getenv("HEXSTRIKE_MCP_URL") or None,
            hexstrike_api_key=os.getenv("HEXSTRIKE_API_KEY") or None,
            assume_authorized=_get_bool("MULTIRECON_ASSUME_AUTHORIZED", False),
            max_scan_targets=_get_int("MULTIRECON_MAX_SCAN_TARGETS", 5),
            wordlist=(
                Path(os.environ["MULTIRECON_WORDLIST"])
                if os.getenv("MULTIRECON_WORDLIST")
                else None
            ),
            default_ports=os.getenv("MULTIRECON_DEFAULT_PORTS", "1-1024"),
        )
        clean_overrides = {k: v for k, v in overrides.items() if v is not None}
        return replace(settings, **clean_overrides)
