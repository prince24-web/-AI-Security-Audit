"""Normalizes raw Gitleaks JSON into the common finding shape."""


def parse_gitleaks(raw: dict) -> list[dict]:
    findings = []
    for f in raw.get("findings", []):
        findings.append({
            "tool": "gitleaks",
            "file": f.get("File", "unknown"),
            "line": f.get("StartLine", 0),
            "issue": f.get("RuleID", "secret-detected"),
            "severity": "HIGH",  # exposed secrets are always treated as high severity
            "message": f.get("Description", "Potential secret detected"),
            "snippet": f.get("Match", "")[:200],  # truncate in case the match is long
        })
    return findings
