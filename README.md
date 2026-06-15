# MultiRecon AI

**A professional multi-agent reconnaissance automation system for authorized penetration testing engagements.**

MultiRecon AI orchestrates 5 specialized agents (OSINT, DNS, Scanner, Correlator, Reporter) to perform automated reconnaissance across passive and active phases, with intelligent LLM-driven decision-making and comprehensive reporting.

---

## 📋 Table of Contents

- [Features](#features)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Configuration](#configuration)
  - [Environment Variables](#environment-variables)
  - [API Keys Setup](#api-keys-setup)
  - [Wordlist Configuration](#wordlist-configuration)
- [Usage](#usage)
  - [CLI Help](#cli-help)
  - [Reconnaissance Modes](#reconnaissance-modes)
  - [Examples](#examples)
- [Docker Deployment](#docker-deployment)
- [Tools & Dependencies](#tools--dependencies)
- [Architecture](#architecture)
- [Output & Reports](#output--reports)
- [Troubleshooting](#troubleshooting)
- [Legal & Authorization](#legal--authorization)

---

## Features

✅ **Multi-Agent Architecture**
- Orchestrator agent manages workflow and strategy
- OSINT agent for passive information gathering
- DNS agent for subdomain enumeration
- Scanner agent for active reconnaissance
- Reporter agent for intelligent synthesis

✅ **Intelligent LLM Integration**
- Free test models via OpenRouter (Llama, DeepSeek, Gemini)
- Production models (Claude, GPT-4.1, Gemini 2.5 Pro)
- Automatic fallback for model failures
- Reasoning-based correlation of findings

✅ **Comprehensive Reconnaissance**
- **Passive**: Shodan, WHOIS, TheHarvester, Censys, Google Dorks, DNS enumeration
- **Active**: Nmap, Nikto, Gobuster, Masscan
- **Optional**: HexStrike MCP integration for 150+ tools

✅ **Flexible Reporting**
- JSON (default), Markdown, PDF formats
- Structured findings with risk levels
- Security recommendations

✅ **Enterprise Ready**
- Docker containerization
- Structured JSON logging
- Retry mechanisms with exponential backoff
- Scope validation before active operations
- Authorization confirmation for active/full modes

---

## Installation

### Prerequisites

- **Python 3.11+**
- **Git**
- **Docker** (optional, recommended for active scanning on Linux/Mac)

### 1. Clone Repository

```bash
git clone https://github.com/yourusername/multiagent.git
cd multiagent
```

### 2. Create Virtual Environment

```bash
python -m venv .venv

# On Windows
.venv\Scripts\Activate.ps1

# On macOS/Linux
source .venv/bin/activate
```

### 3. Install Project

```bash
pip install -e .
```

### 4. Configure Environment

```bash
# Copy example configuration
cp .env.example .env

# Edit .env with your API keys (optional)
nano .env  # or use your preferred editor
```

---

## Quick Start

### Passive Reconnaissance (No API Keys Required)

```bash
python multiRecon.py --target example.com --mode passive
```

### Active Reconnaissance (Requires Authorization)

```bash
python multiRecon.py \
  --target example.com \
  --mode active \
  --confirm-authorized
```

### Full Reconnaissance (Passive + Active)

```bash
python multiRecon.py \
  --target example.com \
  --mode full \
  --confirm-authorized \
  --format md \
  --format pdf
```

**Reports are saved to `mission_outputs/` directory**

---

## Configuration

### Environment Variables

Copy `.env.example` to `.env` and configure:

```bash
# ============================================================================
# OpenRouter (Required for LLM - FREE models available in test phase)
# ============================================================================
OPENROUTER_API_KEY=sk-or-v1-xxx  # Get from https://openrouter.ai
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
MULTIRECON_PROFILE=test           # Options: test (free), prod (paid)

# ============================================================================
# Optional: Passive Reconnaissance APIs (Leave blank to skip)
# ============================================================================
SHODAN_API_KEY=                   # https://www.shodan.io/api
CENSYS_API_ID=                    # https://censys.io/api
CENSYS_API_SECRET=
SERPAPI_API_KEY=                  # https://serpapi.com (Google Dorks)
SECURITYTRAILS_API_KEY=           # https://securitytrails.com (DNS History)

# ============================================================================
# Optional: HexStrike MCP (150+ pentest tools)
# ============================================================================
HEXSTRIKE_MCP_URL=                # MCP server endpoint
HEXSTRIKE_API_KEY=

# ============================================================================
# Runtime Configuration
# ============================================================================
MULTIRECON_AGENT_TIMEOUT=300      # Agent timeout in seconds
MULTIRECON_TOOL_TIMEOUT=120       # Tool timeout in seconds
MULTIRECON_RETRY_ATTEMPTS=1       # Retry attempts for failed tools
MULTIRECON_RETRY_DELAY=1.0        # Delay between retries (seconds)
MULTIRECON_OUTPUT_DIR=mission_outputs  # Report output directory
MULTIRECON_DEFAULT_PORTS=1-1024   # Default port range for Nmap
MULTIRECON_MAX_SCAN_TARGETS=5     # Maximum targets for active scanning
MULTIRECON_WORDLIST=              # Path to wordlist for Gobuster

# ============================================================================
# DEVELOPMENT ONLY: Skip authorization for active/full modes
# Use --confirm-authorized flag instead for production
# ============================================================================
MULTIRECON_ASSUME_AUTHORIZED=false
```

### API Keys Setup

#### OpenRouter (Free Test Models)

1. Visit [https://openrouter.ai](https://openrouter.ai)
2. Sign up (free)
3. Copy API key from dashboard
4. Add to `.env`:
   ```bash
   OPENROUTER_API_KEY=sk-or-v1-your-key-here
   ```
5. **No cost for test profile** - uses free models (Llama, DeepSeek, Gemini)

#### Shodan (Optional - Exposed Services Discovery)

1. Visit [https://www.shodan.io](https://www.shodan.io)
2. Create account
3. Get API key from account settings
4. Add to `.env`:
   ```bash
   SHODAN_API_KEY=your-shodan-key
   ```

#### Censys (Optional - Asset Inventory)

1. Visit [https://censys.io](https://censys.io)
2. Register
3. Get API ID and Secret from "My Account" → "API"
4. Add to `.env`:
   ```bash
   CENSYS_API_ID=your-id
   CENSYS_API_SECRET=your-secret
   ```

#### SerpAPI (Optional - Google Dorks)

1. Visit [https://serpapi.com](https://serpapi.com)
2. Sign up
3. Copy API key
4. Add to `.env`:
   ```bash
   SERPAPI_API_KEY=your-key
   ```

#### SecurityTrails (Optional - DNS History)

1. Visit [https://securitytrails.com](https://securitytrails.com)
2. Register
3. Get API key from settings
4. Add to `.env`:
   ```bash
   SECURITYTRAILS_API_KEY=your-key
   ```

### Wordlist Configuration

**Required for Gobuster directory brute-forcing**

#### Get a Wordlist

**Option 1: Use built-in SecLists (Recommended)**

```bash
# Clone SecLists repository
git clone https://github.com/danielmiessler/SecLists.git
```

**Option 2: Download common wordlists**

```bash
# Small wordlist (1KB - 10KB)
wget https://raw.githubusercontent.com/danielmiessler/SecLists/master/Discovery/Web-Content/common.txt

# Medium wordlist (100KB)
wget https://raw.githubusercontent.com/danielmiessler/SecLists/master/Discovery/Web-Content/directory-list-2.3-medium.txt

# Large wordlist (1MB+)
wget https://raw.githubusercontent.com/danielmiessler/SecLists/master/Discovery/Web-Content/directory-list-2.3-big.txt
```

#### Configure in `.env`

```bash
# Option 1: Absolute path
MULTIRECON_WORDLIST=/path/to/wordlist.txt

# Option 2: Relative path from project root
MULTIRECON_WORDLIST=wordlists/common.txt
```

#### Use via CLI

```bash
python multiRecon.py \
  --target example.com \
  --mode active \
  --confirm-authorized \
  --wordlist /path/to/wordlist.txt
```

---

## Usage

### CLI Help

```bash
python multiRecon.py --help
```

**Output:**

```
usage: multiRecon.py [-h] --target TARGET [--scope SCOPE]
                     [--mode {actif,active,complet,full,passif,passive}]
                     [--format {md,json,pdf}] [--output-dir OUTPUT_DIR]
                     [--profile {test,prod}] [--ports PORTS]
                     [--wordlist WORDLIST]
                     [--max-scan-targets MAX_SCAN_TARGETS]
                     [--tool-timeout TOOL_TIMEOUT]
                     [--agent-timeout AGENT_TIMEOUT] [--retries RETRIES]
                     [--enable-masscan] [--confirm-authorized]
                     [--log-file LOG_FILE] [--verbose] [--version]

MultiRecon AI - multi-agent reconnaissance automation for authorized
engagements.

OPTIONS:
  -h, --help                   Show this help message and exit
  
  --target TARGET              Target domain, IP, URL, or CIDR. REQUIRED.
                               Examples: example.com, 192.168.1.0/24, 10.0.0.5:8080
  
  --scope SCOPE                Authorized scope entry. Repeat or comma-separate.
                               Defaults to --target.
                               Examples: --scope example.com --scope api.example.com
                                         --scope "example.com,mail.example.com"
  
  --mode {passif,passive,actif,active,complet,full}
                               Reconnaissance mode (default: passive)
                               - passive:  OSINT + DNS enumeration only
                               - active:   Port scanning, web scanning, directory brute-force
                               - full:     Passive phase first, then active phase
                               English and French aliases supported.
  
  --format {md,json,pdf}       Additional report format (repeat for multiple)
                               Default: JSON only. Examples:
                               --format md --format pdf
  
  --output-dir OUTPUT_DIR      Directory for report artifacts.
                               Default: mission_outputs
  
  --profile {test,prod}        LLM model profile (default: test)
                               - test: Free models (Llama, DeepSeek, Gemini)
                               - prod: Paid models (Claude, GPT-4.1, Gemini 2.5 Pro)
  
  --ports PORTS                Port range for active scans.
                               Default: 1-1024
                               Examples: --ports "80,443" --ports "1-65535"
  
  --wordlist WORDLIST          Wordlist path for Gobuster directory brute-force.
                               Must be configured for directory enumeration.
                               Example: --wordlist /opt/SecLists/Discovery/Web-Content/common.txt
  
  --max-scan-targets MAX_SCAN_TARGETS
                               Maximum targets to actively scan (default: 5)
                               Example: --max-scan-targets 10
  
  --tool-timeout TOOL_TIMEOUT  Timeout per tool in seconds (default: 120)
                               Example: --tool-timeout 300
  
  --agent-timeout AGENT_TIMEOUT
                               Timeout per agent in seconds (default: 300)
                               Example: --agent-timeout 600
  
  --retries RETRIES            Retry attempts for tool exceptions (default: 1)
                               Example: --retries 3
  
  --enable-masscan             Enable optional Masscan execution (high-speed scanning)
                               Only used in active/full modes
  
  --confirm-authorized         Confirm written authorization for active/full reconnaissance.
                               REQUIRED for active and full modes.
                               This is a safety mechanism - use --confirm-authorized
  
  --log-file LOG_FILE          Optional JSON log file path for structured logging
                               Example: --log-file scan.log
  
  --verbose                    Enable debug logging (verbose output)
  
  --version                    Show program version and exit
```

### Reconnaissance Modes

#### **Passive Mode** (No Authorization Required)

```bash
python multiRecon.py --target example.com --mode passive
```

**What it does:**
- OSINT agent: Shodan, WHOIS, TheHarvester, Censys, Google Dorks
- DNS agent: Subfinder, Amass, DNSPython, Certificate Transparency, DNS History
- **Time:** 30-120 seconds

**Tools Used:**
- ✅ OSINT: shodan_search, whois_lookup, theharvester_run, censys_query, google_dork
- ✅ DNS: dnspython_query, certificate_transparency, subfinder_run, amass_passive, dns_history_check

---

#### **Active Mode** (Requires `--confirm-authorized`)

```bash
python multiRecon.py \
  --target example.com \
  --mode active \
  --confirm-authorized \
  --wordlist /path/to/wordlist.txt
```

**What it does:**
- Scanner agent: Nmap, Nikto, Gobuster, Masscan
- **Time:** 5 minutes - 1 hour (depends on scope)

**Tools Used:**
- ✅ Nmap: Port scanning, service detection, OS detection
- ✅ Nikto: Web vulnerability scanning
- ✅ Gobuster: Directory/file brute-force (requires `--wordlist`)
- ⚠️ Masscan: High-speed network scanning (optional, use `--enable-masscan`)

---

#### **Full Mode** (Passive + Active)

```bash
python multiRecon.py \
  --target example.com \
  --mode full \
  --confirm-authorized \
  --wordlist /path/to/wordlist.txt \
  --format md \
  --format pdf
```

**What it does:**
1. Runs passive reconnaissance first
2. Uses passive results to guide active scanning
3. Correlates all findings
4. Generates comprehensive report

**Time:** 1-2 hours for medium-sized targets

---

### Examples

#### Example 1: Quick Passive Scan

```bash
python multiRecon.py --target ensat.ac.ma --mode passive
```

**Output:**
```
Mission completed: ensat.ac.ma (passive)
Completed agents: osint, dns, reporter
Correlated findings: 3
Reports:
  json: mission_outputs/multirecon_ensat.ac.ma_2026-06-15T183629Z0000.json
```

---

#### Example 2: Active Scan with All Report Formats

```bash
python multiRecon.py \
  --target 127.0.0.1 \
  --mode active \
  --confirm-authorized \
  --wordlist /opt/wordlists/common.txt \
  --format json \
  --format md \
  --format pdf \
  --ports "80,443,8080"
```

---

#### Example 3: Full Scan with Custom Timeouts

```bash
python multiRecon.py \
  --target example.com \
  --mode full \
  --confirm-authorized \
  --wordlist /opt/SecLists/Discovery/Web-Content/common.txt \
  --agent-timeout 600 \
  --tool-timeout 180 \
  --max-scan-targets 3 \
  --verbose
```

---

#### Example 4: Using Production Models

```bash
python multiRecon.py \
  --target example.com \
  --mode passive \
  --profile prod
```

⚠️ **Requires API keys:**
- Claude Sonnet 4.5 (Anthropic)
- GPT-4.1 (OpenAI)
- Gemini 2.5 Pro (Google)

---

#### Example 5: Scope Definition

```bash
# Multiple targets
python multiRecon.py \
  --target example.com \
  --scope example.com \
  --scope api.example.com \
  --scope mail.example.com \
  --mode active \
  --confirm-authorized

# Or comma-separated
python multiRecon.py \
  --target example.com \
  --scope "example.com,api.example.com,mail.example.com" \
  --mode active \
  --confirm-authorized
```

---

#### Example 6: Custom Output Directory

```bash
python multiRecon.py \
  --target example.com \
  --mode passive \
  --output-dir ./reports/2026-06-15
```

---

#### Example 7: Logging to File

```bash
python multiRecon.py \
  --target example.com \
  --mode active \
  --confirm-authorized \
  --log-file scan_2026-06-15.log \
  --verbose
```

---

#### Example 8: French Mode Aliases

```bash
# These are equivalent:
python multiRecon.py --target example.com --mode passif
python multiRecon.py --target example.com --mode passive

python multiRecon.py --target example.com --mode actif --confirm-authorized
python multiRecon.py --target example.com --mode active --confirm-authorized

python multiRecon.py --target example.com --mode complet --confirm-authorized
python multiRecon.py --target example.com --mode full --confirm-authorized
```

---

## Docker Deployment

Docker is **recommended for active/full scans** because it includes all necessary tools (Nmap, Nikto, etc.).

### Build Docker Image

```bash
docker build -f docker/Dockerfile -t multirecon:latest .
```

### Run Passive Scan

```bash
docker run --rm multirecon:latest \
  --target example.com \
  --mode passive
```

### Run Active Scan (with Output Persistence)

```bash
docker run --rm \
  --network host \
  -v "$(pwd)/mission_outputs:/app/mission_outputs" \
  multirecon:latest \
  --target 127.0.0.1:5000 \
  --mode active \
  --confirm-authorized
```

### Run with Custom Wordlist

```bash
docker run --rm \
  --network host \
  -v "$(pwd)/mission_outputs:/app/mission_outputs" \
  -v "/path/to/wordlist.txt:/app/wordlist.txt" \
  multirecon:latest \
  --target example.com \
  --mode active \
  --confirm-authorized \
  --wordlist /app/wordlist.txt
```

### Run with Custom Environment

```bash
docker run --rm \
  --network host \
  -e OPENROUTER_API_KEY=your-key \
  -e SHODAN_API_KEY=your-key \
  -e MULTIRECON_PROFILE=prod \
  -v "$(pwd)/mission_outputs:/app/mission_outputs" \
  multirecon:latest \
  --target example.com \
  --mode full \
  --confirm-authorized
```

---

## Tools & Dependencies

### Native Tools (Installed Automatically via Docker)

| Tool | Purpose | Mode | Installation |
|------|---------|------|--------------|
| **Nmap** | Port scanning & service detection | Active | `apt-get install nmap` |
| **Nikto** | Web vulnerability scanning | Active | Cloned from GitHub |
| **Gobuster** | Directory/file brute-force | Active | `apt-get install gobuster` |
| **Masscan** | High-speed network scanning | Active (optional) | `apt-get install masscan` |
| **whois** | WHOIS lookup | Passive | `apt-get install whois` |
| **dnsutils** | DNS queries (dig, nslookup) | Passive | `apt-get install dnsutils` |
| **curl** | HTTP requests | Passive | `apt-get install curl` |

### Python Packages (Auto-installed)

```bash
agno>=1.7.0              # LLM agent framework
langgraph>=0.2.0         # Agent orchestration
python-dotenv>=1.0.1     # Environment configuration
jinja2>=3.1.4            # Report templating
weasyprint>=62.0         # PDF generation
dnspython>=2.6.1         # DNS queries
```

### Optional Binaries for Local Use

For Windows/macOS without Docker:

```bash
# macOS (via Homebrew)
brew install nmap whois

# Windows (via Chocolatey)
choco install nmap nikto gobuster whois

# Linux (via apt)
sudo apt-get install nmap nikto gobuster whois dnsutils
```

---

## Architecture

### Agent System

```
┌─────────────────────────────────────────────────────────────┐
│                    Orchestrator Agent                       │
│  Manages workflow, strategy, and state (MissionState)      │
└──────────────────────┬──────────────────────────────────────┘
                       │
        ┌──────────────┴──────────────┐
        │                             │
    ┌───▼─────────┐         ┌────────▼────┐
    │ OSINT Agent │         │  DNS Agent  │
    │ (Passive)   │         │  (Passive)  │
    │             │         │             │
    │ - Shodan    │         │ - Subfinder │
    │ - WHOIS     │         │ - Amass     │
    │ - Harvester │         │ - CT Logs   │
    │ - Censys    │         │ - DNSPython │
    │ - Google    │         │ - DNS Hist. │
    └─────────────┘         └─────────────┘
        │                          │
        └──────────┬───────────────┘
                   │
        ┌──────────▼──────────┐
        │  Correlator Agent   │
        │  (LLM-based)        │
        │ Analyze findings    │
        └──────────┬──────────┘
                   │
        ┌──────────▼──────────────┐
        │  Scanner Agent (Active) │
        │                         │
        │ - Nmap                  │
        │ - Nikto                 │
        │ - Gobuster              │
        │ - Masscan (optional)    │
        └──────────┬──────────────┘
                   │
        ┌──────────▼──────────────┐
        │  Reporter Agent         │
        │                         │
        │ Generate reports        │
        │ JSON, MD, PDF           │
        └─────────────────────────┘
```

### Data Flow

```
Target
  ↓
Orchestrator validates scope & authorization
  ↓
  ├─→ OSINT + DNS (parallel) [if passive/full]
  │    ↓
  │    Correlator (LLM analysis)
  │    ↓
  └─→ Scanner [if active/full]
       ↓
       Reporter generates output
       ↓
       mission_outputs/
```

### State Management

- **In-Memory**: All data stored in `MissionState` TypedDict
- **No Persistence**: Data lost after mission completes (by design)
- **Shared State**: All agents read/write to same `MissionState`

---

## Output & Reports

### Report Formats

#### JSON (Default, Always Generated)

```bash
python multiRecon.py --target example.com --mode passive
```

**Output:** `mission_outputs/multirecon_example.com_2026-06-15T123456Z0000.json`

**Contains:**
- All raw findings (OSINT, DNS, scanner results)
- Tool execution logs
- Correlated risks with recommendations
- Metadata (profile, models, ports, scope)

---

#### Markdown

```bash
python multiRecon.py --target example.com --mode passive --format md
```

**Output:** `mission_outputs/multirecon_example.com_2026-06-15T123456Z0000.md`

**Readable format suitable for:**
- Email reports
- Wiki/documentation
- Sharing with non-technical stakeholders

---

#### PDF

```bash
python multiRecon.py --target example.com --mode passive --format pdf
```

**Output:** `mission_outputs/multirecon_example.com_2026-06-15T123456Z0000.pdf`

**Professional format with:**
- Header/footer
- Table of contents
- Charts and statistics
- Page numbers

---

### Report Structure

```json
{
  "target": "example.com",
  "scope": ["example.com"],
  "mission_type": "passive",
  "osint_findings": {
    "ips": [],
    "emails": [],
    "employees": [],
    "technologies": [],
    "exposed_services": [],
    "tool_results": {}
  },
  "dns_findings": {
    "subdomains": [],
    "dns_records": {},
    "mail_config": {},
    "misconfigs": []
  },
  "correlations": [
    {
      "risk": "low|medium|high|critical",
      "title": "Finding title",
      "evidence": ["evidence 1", "evidence 2"],
      "recommendation": "Action to take"
    }
  ],
  "report_paths": {
    "json": "/path/to/report.json",
    "md": "/path/to/report.md",
    "pdf": "/path/to/report.pdf"
  }
}
```

---

## Troubleshooting

### Issue: "OPENROUTER_API_KEY not found"

**Solution:**

```bash
# Create .env file
cp .env.example .env

# Edit .env and add your key
OPENROUTER_API_KEY=sk-or-v1-xxxxx
```

### Issue: "Tool X is not installed"

**For active scans, use Docker:**

```bash
docker build -f docker/Dockerfile -t multirecon:latest .
docker run --rm --network host multirecon --target example.com --mode active --confirm-authorized
```

**Or install tools locally:**

```bash
# macOS
brew install nmap

# Windows (Chocolatey)
choco install nmap

# Linux
sudo apt-get install nmap nikto gobuster
```

### Issue: "Gobuster wordlist is not configured"

**Solution:**

```bash
# Download wordlist
wget https://raw.githubusercontent.com/danielmiessler/SecLists/master/Discovery/Web-Content/common.txt

# Run with wordlist
python multiRecon.py \
  --target example.com \
  --mode active \
  --confirm-authorized \
  --wordlist ./common.txt
```

### Issue: "Nikto failed: Required module not found"

**Solution:** Use Docker (includes all dependencies)

```bash
docker run --rm --network host multirecon --target example.com --mode active --confirm-authorized
```

### Issue: "Authorization required for active mode"

**Solution:**

```bash
# Add --confirm-authorized flag
python multiRecon.py \
  --target example.com \
  --mode active \
  --confirm-authorized
```

### Issue: Scan taking too long

**Adjust timeouts:**

```bash
python multiRecon.py \
  --target example.com \
  --mode active \
  --confirm-authorized \
  --agent-timeout 600 \
  --tool-timeout 240 \
  --max-scan-targets 2
```

### Issue: "Connection refused" or network errors

**For Docker:**

```bash
# Ensure network connectivity
docker run --rm --network host multirecon --target example.com
```

---

## Development & Testing

### Run Unit Tests

```bash
python -m pytest tests/ -v
```

### Run Specific Test

```bash
python -m pytest tests/test_orchestrator.py -v
```

### Manual Testing

```bash
# Passive test
python multiRecon.py --target example.com --mode passive

# Active test (authorized)
python multiRecon.py --target 127.0.0.1 --mode active --confirm-authorized

# With verbose logging
python multiRecon.py --target example.com --mode passive --verbose
```

---

## Legal & Authorization

⚠️ **CRITICAL LEGAL NOTICE**

This tool is **exclusively for legitimate security work** with **explicit written authorization**.

**Allowed Use:**
✅ Authorized penetration testing engagements
✅ Security research on your own systems
✅ Educational purposes on lab environments (HackTheBox, TryHackMe)
✅ Bug bounty programs with written scope

**Prohibited Use:**
❌ Scanning third-party systems without signed contract
❌ Unauthorized access to networks
❌ Circumventing security controls
❌ Collecting data without consent
❌ Violating GDPR or local privacy laws

**Always:**
1. Obtain written authorization before scanning
2. Define clear scope in engagement document
3. Respect target's systems and data
4. Follow applicable laws and regulations
5. Use `--confirm-authorized` flag as proof of intent

---

## Support & Contributing

### Issues & Bugs

Open an issue on GitHub with:
- Target type (domain, IP, CIDR)
- Reconnaissance mode used
- Full command with `--verbose` output
- Error messages from `.log` file

### Feature Requests

Suggest enhancements in GitHub Issues with use case details

### Contributing

Pull requests welcome! Please:
1. Follow PEP 8 style guide
2. Add type hints
3. Include tests
4. Update documentation

---

## Version 

**Version:** 0.1.0

---

## Quick Reference Card

```bash
# Passive scan (free models)
python multiRecon.py --target example.com --mode passive

# Active scan (requires authorization)
python multiRecon.py --target example.com --mode active --confirm-authorized --wordlist /path/to/wordlist.txt

# Full scan with all reports
python multiRecon.py --target example.com --mode full --confirm-authorized --format md --format pdf

# Docker (recommended for active)
docker build -f docker/Dockerfile -t multirecon:latest .
docker run --rm --network host -v "$(pwd)/mission_outputs:/app/mission_outputs" multirecon --target example.com --mode active --confirm-authorized

# Get help
python multiRecon.py --help

# Show version
python multiRecon.py --version
```
