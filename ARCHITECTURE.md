# 🛡️ Architecture & Under-the-Hood Breakdown

This document provides a comprehensive technical breakdown of how the **AI Security Audit Pipeline for Vibe-Coded Applications** operates under the hood.

---

## 1. High-Level Architecture

The pipeline orchestrates static application security testing (SAST), secret scanning, software composition analysis (SCA), intelligent filtering, and generative AI remediation into an automated end-to-end workflow:

```mermaid
flowchart TD
    Target["Target Directory / Codebase"] --> CLI["CLI Ingestion (main.py)"]
    
    subgraph S1 ["Stage 1: Multi-Engine Scanners"]
        CLI --> S_SAST["Semgrep OSS (AST Engine)"]
        CLI --> S_SEC["Gitleaks (Secret Engine)"]
        CLI --> S_DEP["Dependency Auditors (pip-audit / npm / cargo)"]
    end

    subgraph S2 ["Stage 2: Parsers & Normalization"]
        S_SAST --> P_SAST["semgrep_parser.py"]
        S_SEC --> P_SEC["gitleaks_parser.py"]
        S_DEP --> P_DEP["dependency_parser.py"]
        P_SAST & P_SEC & P_DEP --> Unified["Unified Finding Schema (Dict)"]
    end

    subgraph S3 ["Stage 3: Context Filtering & Deduplication"]
        Unified --> F_SEV["Severity Filter (SEVERITY_RANK >= Threshold)"]
        F_SEV --> F_DEDUP["Tuple-based Deduplication Engine"]
    end

    subgraph S4 ["Stage 4: AI Transformation"]
        F_DEDUP --> AI_Prompt["ai/prompts.py (Prompt Builder)"]
        AI_Prompt --> AI_Engine["ai/gemini.py (Google GenAI Client)"]
        AI_Engine --> Model["Gemini 3.6 Flash"]
        Model --> Remediation["Structured JSON Remediation"]
    end

    subgraph S5 ["Stage 5: Report Synthesis"]
        Remediation --> Gen["reports/report_generator.py"]
        F_DEDUP -.->|If --skip-ai| Gen
        Gen --> Out["output/reports/report.md"]
    end
```

---

## 2. Stage-by-Stage Implementation

### Stage 1: Isolation & Multi-Engine Scanning (`scanners/`)

Each scanner is encapsulated into its own execution module using Python's `subprocess` runtime with automated executable resolution:

1. **Semgrep OSS (`scanners/semgrep.py`):**
   - Operates on the code's **Abstract Syntax Tree (AST)** rather than simple text matching.
   - Evaluates syntactic patterns such as command execution with unescaped shell concatenation (`subprocess.run(..., shell=True)`), SQL queries formatted without parameterization, and arbitrary code execution vectors (`eval()`).
   - Supports local offline rule suites (`rules/basic.yml`) or the remote dynamic community registry (`--config auto`).

2. **Gitleaks (`scanners/gitleaks.py`):**
   - Employs entropy analysis and regex pattern matching to identify leaked credentials, API tokens (AWS, GCP, GitHub, Slack), private keys, and hardcoded authentication secrets.
   - Executes with `--no-git` to support non-versioned folders or point-in-time code drops.

3. **Native Dependency Auditors (`scanners/dependency_audit.py`):**
   - Automatically detects manifest files present in the root of the target project:
     - `requirements.txt` $\to$ invokes `pip-audit -r requirements.txt -f json`
     - `package.json` $\to$ invokes `npm audit --json`
     - `Cargo.toml` $\to$ invokes `cargo audit --json`
   - Queries vulnerability databases (PyPI Advisory Database, OSV, National Vulnerability Database) for known CVEs.

---

### Stage 2: Normalization & Schema Unification (`parsers/`)

Raw outputs from security scanners differ drastically in structure:
- **Semgrep** outputs a nested object with `results[].extra.message`, `results[].extra.severity`, and line numbers.
- **Gitleaks** outputs an array of leak definitions with `Match`, `Secret`, and `StartLine`.
- **pip-audit** outputs package arrays with vulnerability lists and advisory links.

The parser layer (`parsers/semgrep_parser.py`, `parsers/gitleaks_parser.py`, `parsers/dependency_parser.py`) converts all scanner output into a **Unified Finding Schema**:

```python
{
    "tool": "semgrep" | "gitleaks" | "pip-audit" | "npm-audit" | "cargo-audit",
    "file": "path/to/vulnerable_file.py",
    "line": 42,
    "issue": "python.lang.security.audit.subprocess-shell-true",
    "severity": "CRITICAL" | "HIGH" | "ERROR" | "MEDIUM" | "WARNING" | "LOW" | "INFO",
    "message": "Human-readable scanner description",
    "snippet": "vulnerable_code_line()"
}
```

---

### Stage 3: Filtering & Deduplication (`main.py`)

Security audits frequently produce extreme noise. Two distinct filtering mechanisms clean the dataset:

1. **Ordinal Severity Filter:**
   Mapped via a monotonic ranking system:
   ```python
   SEVERITY_RANK = {
       "INFO": 0,
       "LOW": 1,
       "WARNING": 1,
       "MEDIUM": 2,
       "ERROR": 3,
       "HIGH": 3,
       "CRITICAL": 4
   }
   ```
   Findings below the user-specified threshold (`--min-severity`) are discarded before hitting the AI layer, protecting LLM quotas.

2. **Finding Deduplication (`deduplicate_findings`):**
   Vulnerability databases frequently register multiple aliases for a single flaw (e.g., both a `CVE-XXXX-XXXX` and a `GHSA-XXXX-XXXX`). The pipeline hashes unique tuples:
   ```python
   key = (finding["tool"], finding["file"], finding["issue"], finding["snippet"])
   ```
   Redundant entries are pruned.

---

### Stage 4: AI Transformation Engine (`ai/`)

For every unique finding that passes the threshold, the pipeline consults Google's **Gemini 3.6 Flash** via `google-genai`:

- **Prompt Contract (`ai/prompts.py`):**
  A system prompt constrains the model to return an unadorned JSON object adhering strictly to four keys:
  ```json
  {
    "explanation": "Plain-English explanation of why this code is dangerous.",
    "exploit_scenario": "Concrete walkthrough of how an attacker abuses this in practice.",
    "fix_recommendation": "Step-by-step guidance on remediating the root cause.",
    "secure_code": "Production-ready, patched replacement code."
  }
  ```

- **Resilience & Rate-Limit Backoff (`ai/gemini.py`):**
  API quotas or temporary surges (`429 Too Many Requests` or `503 Service Unavailable`) are intercepted by `_parse_retry_delay()`. The runner parses the server's requested cooldown delay, waits the required duration with a safety buffer, and retries up to 3 times before graceful degradation.

---

### Stage 5: Structured Report Generation (`reports/`)

The report compiler (`reports/report_generator.py`) synthesizes findings and remediations into a clean GitHub-Flavored Markdown report:
- Severity headers annotated with visual badges (🔴 Critical, 🟠 High / Error, 🟡 Medium / Warning, 🔵 Low / Info).
- Side-by-side display of the original vulnerable code snippet alongside the AI-generated secure replacement.
- Exploit scenarios and architectural explanations ready for direct inclusion in code reviews or pull requests.

---

## 3. Project Directory Map

```text
C:\Users\hp\Desktop\Security audit Ai\
├── ai/
│   ├── gemini.py              # Gemini client, retry backoff & JSON cleaner
│   └── prompts.py             # Structured remediation prompt template
├── docker/
│   └── runner.py              # Containerized execution interface (future expansion)
├── output/
│   ├── reports/               # Generated Markdown reports
│   └── scans/                 # Intermediate raw scanner JSON dumps
├── parsers/
│   ├── dependency_parser.py   # Normalizer for pip, npm, and cargo
│   ├── gitleaks_parser.py     # Normalizer for exposed secrets
│   └── semgrep_parser.py      # Normalizer for SAST rules
├── reports/
│   └── report_generator.py    # Markdown report formatter & generator
├── rules/
│   └── basic.yml              # Local offline Semgrep rule definitions
├── scanners/
│   ├── dependency_audit.py    # Manifest discovery & package auditing
│   ├── gitleaks.py            # Secret scanner wrapper
│   └── semgrep.py             # SAST AST scanner wrapper
├── test_project/
│   ├── app.py                 # Sample vulnerable application
│   └── requirements.txt       # Outdated dependency fixtures
├── utils/
│   ├── file_utils.py          # Filesystem helpers
│   └── logger.py              # Structured logging utility
├── .env                       # API keys and environment configuration
├── main.py                    # Pipeline orchestration entry point
└── requirements.txt           # Python dependencies
```
