# 🛡️ AI Security Audit Pipeline for Vibe-Coded Applications

> Automatically scan AI-generated applications for security vulnerabilities, filter noisy results, and generate AI-powered remediation suggestions with secure replacement code.

---

##  Overview

The rise of generative AI allows developers, solo founders, and engineers to **vibe code**—chatting entire functional applications into existence at incredible speed.

While this dramatically accelerates software development, it also increases the likelihood of introducing insecure code, exposed secrets, outdated dependencies, and AI-generated security mistakes.

This project is an automated security pipeline that bridges the gap between raw security scan data and actionable remediation.

Instead of forcing developers to manually inspect thousands of lines of scanner output, the pipeline combines industry-standard open-source security tools with Google's Gemini API to produce human-readable explanations and secure code fixes.

---

#  Features

- 🔍 Automated security scanning
- 🔐 Secret detection
- 📦 Dependency vulnerability auditing
- 🧹 Intelligent filtering of noisy scanner output
- 🤖 AI-generated explanations
- 🛠️ Secure replacement code generation
- 🐳 Runs scanners inside Docker containers
- 📄 Generates structured security audit reports

---

# 🚀 Getting Started & How to Use

### 1. Prerequisites

- **Python 3.11** (Recommended on Windows for pre-built Semgrep binary wheels)
- **Gitleaks**:
  - **Windows:** Download binary from [Gitleaks GitHub Releases](https://github.com/gitleaks/gitleaks/releases) and place `gitleaks.exe` on your `PATH` (or run `winget install Gitleaks.Gitleaks`).
  - **macOS:** `brew install gitleaks`
  - **Linux:** `curl -sSL https://raw.githubusercontent.com/gitleaks/gitleaks/master/scripts/install.sh | sh`
- **Google Gemini API Key:** Obtain from [Google AI Studio](https://aistudio.google.com/apikey).

---

### 2. Installation

```bash
# Clone the repository
git clone https://github.com/prince24-web/-AI-Security-Audit.git
cd -AI-Security-Audit

# Create and activate a virtual environment (Python 3.11 recommended)
python -m venv .venv

# On Windows (PowerShell):
.\.venv\Scripts\Activate.ps1
# On macOS/Linux:
source .venv/bin/activate

# Install Python dependencies
pip install -r requirements.txt
```

---

### 3. Environment Configuration

Copy the example configuration file and add your Gemini API key:

```bash
# Windows (PowerShell)
Copy-Item .env.example .env

# macOS / Linux
cp .env.example .env
```

Open `.env` and set your key:
```env
GEMINI_API_KEY=your_actual_gemini_api_key_here
# Optional: customize model (default: gemini-3.6-flash)
GEMINI_MODEL=gemini-3.6-flash
```

---

### 4. Running an Audit

```bash
# 1. Full Audit with AI Remediation (Gemini 3.6 Flash)
python main.py /path/to/target/project

# 2. Fast Audit without AI (raw scanner findings only, fast & offline)
python main.py /path/to/target/project --skip-ai

# 3. Filter by Severity threshold (LOW, MEDIUM, HIGH, CRITICAL)
python main.py /path/to/target/project --min-severity MEDIUM

# 4. Custom Report Output Path
python main.py /path/to/target/project --out output/reports/my_audit.md

# 5. Offline / Local Semgrep Rules (avoids remote registry download)
python main.py /path/to/target/project --semgrep-config rules/basic.yml
```

The generated report will be saved to `output/reports/report.md` by default.

---

### 5. Test Against the Included Sample App

The repository includes a deliberately vulnerable test app in `test_project/` containing SQL injection, command injection, unsafe `eval()`, and outdated pinned dependencies.

```bash
# Fast check (without AI)
python main.py test_project --skip-ai --min-severity LOW

# Full run with AI remediation
python main.py test_project --min-severity MEDIUM
```

---

### ⚙️ Command-Line Options Reference

| Flag | Default | Description |
| :--- | :--- | :--- |
| `target_dir` | *(Required)* | Path to the codebase or directory to audit. |
| `--min-severity` | `LOW` | Minimum severity to include in the report (`LOW`, `MEDIUM`, `HIGH`, `CRITICAL`). |
| `--skip-ai` | `False` | Skip LLM remediation calls and output raw scanner findings only. |
| `--out` | `output/reports/report.md` | Path where the markdown report will be saved. |
| `--semgrep-config` | `auto` | Semgrep ruleset: `'auto'` (pulls community rules online) or a local file e.g. `rules/basic.yml`. |

---

#  Core Workflow

The prototype follows a five-stage pipeline.

## 1. Isolation & Ingestion

Point the script at any local project directory (for example, a vibe-coded web application).

The pipeline prepares the project for analysis while keeping the host environment isolated.

---

## 2. Automated Scanning

Multiple security engines are launched in isolated containers to inspect the project.

The scanners analyze:

- Source code
- Project dependencies
- Exposed credentials
- Git history
- Configuration files

---

## 3. Context Filtering

Security scanners produce extremely verbose JSON outputs.

The pipeline extracts only the information developers actually need, including:

- Vulnerable file
- Line number
- Security issue
- Severity
- Vulnerable code snippet

Thousands of unnecessary lines are discarded.

---

## 4. AI Transformation

The cleaned findings are sent to **Gemini 3.6 Flash** (or your configured `GEMINI_MODEL`).

Instead of presenting confusing security alerts, Gemini:

- explains each vulnerability in plain English
- describes how an attacker could exploit it
- recommends best practices
- generates secure replacement code

---

## 5. Security Report Generation

A structured report is generated containing every discovered vulnerability and its corresponding fix.

---

#  Technologies Used

## Semgrep OSS

### Purpose

Static Application Security Testing (SAST)

### What it does

Semgrep scans source code without executing it and detects insecure coding patterns such as:

- SQL Injection
- Command Injection
- Insecure Authentication
- Broken Access Control
- Hardcoded Credentials
- Unsafe API usage

### Why it's used

It provides highly accurate JSON reports describing exactly where security rules are violated.

---

## Gitleaks

### Purpose

Secret Detection

### What it does

Scans:

- source code
- git history
- configuration files

to detect accidentally exposed:

- API Keys
- Database passwords
- Tokens
- Webhooks
- Private Keys
- Secrets

### Why it's used

Prevents sensitive credentials from being leaked to GitHub or production servers.

---

## Native Dependency Auditors

Examples:

- npm audit
- pip-audit
- cargo audit

### What they do

Inspect dependency manifest files such as:

- package.json
- requirements.txt
- Cargo.toml

and compare installed packages against known vulnerability databases.

### Why they're used

Detect vulnerable third-party libraries introduced by AI-generated code.

---

## Docker Desktop

### Purpose

Containerized execution

### What it does

Runs all security scanners inside isolated Docker containers.

### Why it's used

- Keeps the host machine clean
- No manual installations required
- Prevents tool conflicts
- Improves reproducibility

---

## Gemini 3.6 Flash (or configured GEMINI_MODEL)

### Purpose

AI Security Consultant

### What it does

Transforms technical scanner output into developer-friendly remediation.

Gemini:

- explains vulnerabilities
- describes exploit scenarios
- recommends fixes
- generates secure replacement code

---

#  Output

For every detected vulnerability, the report includes:

## 📁 Location

- File name
- Exact line number

---

## ⚠️ Threat Explanation

A simple explanation describing:

- what is wrong
- why it is dangerous
- how an attacker could exploit it

---

## 🛠️ Secure Replacement

A rewritten, production-ready code block that can replace the vulnerable implementation.

---

# 📂 Suggested Project Structure

```
security-audit-pipeline/
│
├── scanners/
│   ├── semgrep.py
│   ├── gitleaks.py
│   ├── dependency_audit.py
│
├── parsers/
│   ├── semgrep_parser.py
│   ├── gitleaks_parser.py
│   ├── dependency_parser.py
│
├── ai/
│   ├── gemini.py
│   ├── prompts.py
│
├── docker/
│   ├── runner.py
│
├── reports/
│   ├── report_generator.py
│
├── utils/
│   ├── file_utils.py
│   ├── logger.py
│
├── output/
│   ├── scans/
│   ├── reports/
│
├── main.py
├── requirements.txt
├── README.md
└── .gitignore
```

---

#  Why This Project Exists

Generative AI has dramatically lowered the barrier to software development.

However, AI-generated applications often contain:

- insecure coding patterns
- leaked credentials
- outdated packages
- dependency vulnerabilities

This project allows developers to continue building rapidly while automatically receiving security guidance that is understandable, actionable, and immediately usable.

---

#  Future Improvements

- Support additional security scanners
- CVE prioritization
- Risk scoring
- Pull request comments
- GitHub Actions integration
- VS Code extension
- Automatic code patch generation
- Multi-language support
- PDF and HTML report generation
- OWASP Top 10 categorization

---

# 🤝 Contributing

Contributions are welcome!

Feel free to open issues, submit pull requests, or suggest new integrations and security scanners.

---

# 📜 License

This project is released under the MIT License.
