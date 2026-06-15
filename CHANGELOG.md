# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-06-15

### Added
- **Initial Release**: Multi-agent reconnaissance automation system
- **5 Specialized Agents**:
  - Orchestrator: Workflow management and strategy
  - OSINT Agent: Passive information gathering (Shodan, WHOIS, TheHarvester, Censys, Google Dorks)
  - DNS Agent: Subdomain enumeration (Subfinder, Amass, DNSPython, Certificate Transparency, DNS History)
  - Scanner Agent: Active reconnaissance (Nmap, Nikto, Gobuster, Masscan)
  - Reporter Agent: Report generation and synthesis

- **LLM Integration**:
  - Free test models via OpenRouter (Llama 4 Maverick, Llama 4 Scout, DeepSeek R1, Qwen3, Gemini 2.5)
  - Production models (Claude Sonnet 4.5, Claude Opus 4, GPT-4.1, Gemini 2.5 Pro, DeepSeek R1)
  - Intelligent correlation and findings synthesis

- **Three Reconnaissance Modes**:
  - Passive: OSINT + DNS enumeration only (no authorization required)
  - Active: Port scanning, web scanning, directory brute-force (requires `--confirm-authorized`)
  - Full: Passive phase first, then active phase

- **Report Formats**:
  - JSON (default, always generated)
  - Markdown (human-readable)
  - PDF (professional format)

- **Security Features**:
  - Scope validation before active operations
  - Authorization confirmation for active/full modes
  - Structured logging with JSON output
  - Retry mechanisms with exponential backoff

- **Docker Support**:
  - Containerized environment with all pentest tools pre-installed
  - Nmap, Nikto, Gobuster, Masscan, whois, dnsutils included
  - Volume mounting for report persistence

- **Configuration**:
  - Environment-driven configuration (.env file)
  - API key support for Shodan, Censys, SerpAPI, SecurityTrails
  - Optional HexStrike MCP integration
  - Customizable timeouts, retry attempts, port ranges

- **CLI Interface**:
  - Comprehensive command-line argument parsing
  - French mode aliases (passif, actif, complet)
  - Help documentation with examples
  - Verbose logging support

- **Documentation**:
  - Comprehensive README with 1000+ lines
  - Configuration guide for all API keys
  - Wordlist setup instructions for Gobuster
  - 8+ real-world usage examples
  - Architecture diagrams and data flow
  - Troubleshooting guide
  - Legal and authorization guidelines

### Fixed
- **Decorator Bug**: Fixed `'Function' object is not callable` issue in agno.tools decorator
  - Modified tools/decorators.py to properly wrap functions while preserving original behavior
  - Ensures all passive and active tools execute correctly

### Changed
- Updated Dockerfile to install Nikto from GitHub (not in standard repos)
- Enhanced error handling for missing tools and APIs

### Technical Details
- **Python**: 3.11+
- **Framework**: Agno 1.7.0+ for LLM agents
- **Orchestration**: LangGraph 0.2.0+ for state management
- **Async**: Full async/await support
- **Dependencies**: Minimal, well-documented in pyproject.toml

### Known Limitations
- Active scanning requires external tools (Nmap, Nikto, Gobuster) - Docker recommended
- Gobuster requires wordlist configuration for directory brute-force
- Some OSINT tools require API keys (all optional)
- Nikto may fail if Perl dependencies missing (use Docker)

### Security Considerations
- All active operations require explicit authorization
- No data persistence - mission state lost after completion
- Scope validation on every active tool call
- GDPR-compliant operation

---

## Roadmap (Future Releases)

### v0.2.0 (Planned)
- [ ] Support for subdomain takeover detection
- [ ] CVE correlation from discovered services
- [ ] Integration with more OSINT sources
- [ ] Enhanced PDF report templates
- [ ] Slack/Discord webhook notifications
- [ ] SQLite database for historical missions

### v0.3.0 (Planned)
- [ ] Web UI dashboard
- [ ] Concurrent multi-target scanning
- [ ] Custom plugin system
- [ ] API server for remote execution
- [ ] Email report delivery

### v1.0.0 (Goal)
- [ ] Production-ready with 100+ test coverage
- [ ] Enterprise features (RBAC, audit logs)
- [ ] Commercial support & SLA
- [ ] Hosted SaaS version
