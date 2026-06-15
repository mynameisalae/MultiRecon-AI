from __future__ import annotations

import ipaddress
from dataclasses import dataclass
from urllib.parse import urlparse


class ScopeValidationError(ValueError):
    pass


def target_to_host(target: str) -> str:
    candidate = target.strip()
    parsed = urlparse(candidate)
    if parsed.scheme and parsed.hostname:
        candidate = parsed.hostname
    else:
        if "/" in candidate:
            try:
                ipaddress.ip_network(candidate, strict=False)
                return candidate.lower()
            except ValueError:
                candidate = candidate.split("/", 1)[0]
        if "@" in candidate:
            candidate = candidate.rsplit("@", 1)[-1]
        if ":" in candidate and not candidate.startswith("["):
            host, maybe_port = candidate.rsplit(":", 1)
            if maybe_port.isdigit():
                candidate = host
        candidate = candidate.strip("[]")
    return candidate.rstrip(".").lower()


@dataclass(frozen=True)
class ScopeEntry:
    raw: str
    domain: str | None = None
    wildcard_domain: str | None = None
    ip_network: ipaddress._BaseNetwork | None = None
    ip_address: ipaddress._BaseAddress | None = None


class ScopeValidator:
    def __init__(self, scope: list[str] | tuple[str, ...] | set[str]) -> None:
        if not scope:
            raise ScopeValidationError("Scope cannot be empty.")
        self.entries = [self._parse_entry(entry) for entry in scope if entry.strip()]
        if not self.entries:
            raise ScopeValidationError("Scope cannot be empty.")

    def contains(self, target: str) -> bool:
        host = target_to_host(target)
        try:
            target_ip = ipaddress.ip_address(host)
        except ValueError:
            target_ip = None

        for entry in self.entries:
            if entry.ip_network and target_ip and target_ip in entry.ip_network:
                return True
            if entry.ip_address and target_ip and target_ip == entry.ip_address:
                return True
            if entry.wildcard_domain and self._matches_wildcard(host, entry.wildcard_domain):
                return True
            if entry.domain and (host == entry.domain or host.endswith("." + entry.domain)):
                return True
        return False

    def require(self, target: str) -> None:
        if not self.contains(target):
            raise ScopeValidationError(f"Target '{target}' is outside authorized scope.")

    @staticmethod
    def _parse_entry(entry: str) -> ScopeEntry:
        raw = entry.strip()
        host = target_to_host(raw)
        if "/" in host:
            try:
                return ScopeEntry(raw=raw, ip_network=ipaddress.ip_network(host, strict=False))
            except ValueError:
                pass
        try:
            return ScopeEntry(raw=raw, ip_address=ipaddress.ip_address(host))
        except ValueError:
            pass
        if host.startswith("*."):
            return ScopeEntry(raw=raw, wildcard_domain=host[2:])
        return ScopeEntry(raw=raw, domain=host)

    @staticmethod
    def _matches_wildcard(host: str, domain: str) -> bool:
        return host.endswith("." + domain) and host != domain
