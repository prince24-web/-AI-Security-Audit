# Setup & Testing Guide

## 1. Install

```bash
# Python tools
pip install -r requirements.txt

# Gitleaks (Go binary, not on PyPI)
# macOS:
brew install gitleaks
# Linux:
curl -sSL https://raw.githubusercontent.com/gitleaks/gitleaks/master/scripts/install.sh | sh
# or download a release directly: https://github.com/gitleaks/gitleaks/releases

# Optional (only if auditing JS/Rust projects too)
npm install -g npm          # npm audit ships with npm itself
cargo install cargo-audit
```

Get a free Gemini API key at https://aistudio.google.com/apikey, then:

```bash
export GEMINI_API_KEY="your-key-here"
```

## 2. Run it

```bash
# Full run against a real project, AI remediation included
python main.py /path/to/target/project

# Only flag medium severity and above
python main.py /path/to/target/project --min-severity MEDIUM

# Skip Gemini calls entirely — just get raw scanner output in the report
# (fast, free, good for checking the scanners themselves work)
python main.py /path/to/target/project --skip-ai

# Custom output location
python main.py /path/to/target/project --out output/reports/my_audit.md
```

The report lands at `output/reports/report.md` by default.

## 3. Test it against the included vulnerable sample app

`test_project/` ships with deliberately broken code (SQL injection, command
injection, `eval()` misuse, a fake hardcoded AWS key, and outdated
dependencies in `requirements.txt`) so you can confirm the pipeline actually
catches things before pointing it at real code.

```bash
python main.py test_project --skip-ai --min-severity LOW
cat output/reports/report.md
```

You should see findings for:
- SQL injection in `get_user()`
- Command injection in `ping_host()`
- Unsafe `eval()` in `load_config()`
- Vulnerable pinned versions of `requests`, `flask`, and `pyyaml`
- The fake AWS key (once Gitleaks is installed)

### A note on Semgrep's `--config=auto`

By default Semgrep pulls community rules from the semgrep.dev registry,
which needs outbound internet access. If you're testing somewhere with
restricted network access (locked-down CI runner, sandboxed VM, etc.),
use the small offline ruleset included here instead:

```bash
python main.py test_project --skip-ai --semgrep-config rules/basic.yml
```

`rules/basic.yml` has a handful of illustrative rules (SQL injection via
string concat, `shell=True` command injection, `eval()` usage, hardcoded
AWS-style keys) — enough to prove the scan → parse → report pipeline works.
For real audits, stick with `--semgrep-config auto` (the default) so you get
Semgrep's full community ruleset.

### Verifying Gitleaks separately

```bash
gitleaks detect --source test_project --no-git -v
```

It should flag the hardcoded string in `test_project/app.py` that looks like
an AWS secret key.

## 4. Run with real AI remediation

Once `GEMINI_API_KEY` is set:

```bash
python main.py test_project --semgrep-config rules/basic.yml
```

This calls Gemini 2.5 Flash for each finding (5 concurrent requests by
default — tune `max_workers` in `main.py`'s `get_remediations()` if you hit
rate limits) and fills in explanation / exploit scenario / fix / secure code
for every entry in the report.

## Known limitations of this prototype

- No Docker isolation yet (`docker/runner.py` is a stub) — scanners run
  directly on your host via subprocess. Fine for auditing your own projects;
  add the Docker layer before pointing this at untrusted third-party code.
- Severity mapping across tools (Semgrep's ERROR/WARNING/INFO vs. npm's
  critical/high/moderate/low) is a rough approximation in `main.py`'s
  `SEVERITY_RANK` — tune it to your needs.
- pip-audit findings don't include a line number (dependency-level, not
  line-level), so those always show `:0` in the report.
