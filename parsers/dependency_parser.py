"""Normalizes pip-audit / npm audit / cargo audit output into the common shape."""


def parse_pip_audit(raw: dict) -> list[dict]:
    findings = []
    for dep in raw.get("dependencies", []):
        name = dep.get("name", "unknown")
        version = dep.get("version", "")
        for vuln in dep.get("vulns", []):
            findings.append({
                "tool": "pip-audit",
                "file": "requirements.txt",
                "line": 0,
                "issue": vuln.get("id", "unknown-cve"),
                "severity": "HIGH",  # pip-audit doesn't grade severity by default; treat as high
                "message": vuln.get("description", f"Vulnerable dependency: {name}=={version}"),
                "snippet": f"{name}=={version}",
            })
    return findings


def parse_npm_audit(raw: dict) -> list[dict]:
    findings = []
    vulnerabilities = raw.get("vulnerabilities", {})
    for name, info in vulnerabilities.items():
        findings.append({
            "tool": "npm-audit",
            "file": "package.json",
            "line": 0,
            "issue": f"vulnerable-package-{name}",
            "severity": info.get("severity", "moderate").upper(),
            "message": f"{name} has a known vulnerability (via {info.get('via', 'unknown')})",
            "snippet": name,
        })
    return findings


def parse_cargo_audit(raw: dict) -> list[dict]:
    findings = []
    for vuln in raw.get("vulnerabilities", {}).get("list", []):
        advisory = vuln.get("advisory", {})
        pkg = vuln.get("package", {})
        findings.append({
            "tool": "cargo-audit",
            "file": "Cargo.toml",
            "line": 0,
            "issue": advisory.get("id", "unknown-advisory"),
            "severity": "HIGH",
            "message": advisory.get("title", "Vulnerable crate"),
            "snippet": f"{pkg.get('name', 'unknown')} {pkg.get('version', '')}",
        })
    return findings


def parse_dependency_audit(raw: dict) -> list[dict]:
    findings = []
    findings += parse_pip_audit(raw.get("pip_audit", {}) or {})
    findings += parse_npm_audit(raw.get("npm_audit", {}) or {})
    findings += parse_cargo_audit(raw.get("cargo_audit", {}) or {})
    return findings
