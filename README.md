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

The cleaned findings are sent to **Gemini 2.5 Flash**.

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

## Gemini 2.5 Flash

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
