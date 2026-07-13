from datetime import datetime
from pathlib import Path

SEVERITY_ICONS = {
    "CRITICAL": "🔴",
    "HIGH": "🟠",
    "ERROR": "🟠",
    "MEDIUM": "🟡",
    "WARNING": "🟡",
    "LOW": "🟢",
    "INFO": "🔵",
}


def _icon(severity: str) -> str:
    return SEVERITY_ICONS.get(severity.upper(), "⚪")


def generate_report(findings: list[dict], remediations: list[dict], out_path: str = "output/reports/report.md") -> str:
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)

    lines = []
    lines.append("# 🛡️ Security Audit Report")
    lines.append(f"\nGenerated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append(f"\nTotal findings: **{len(findings)}**\n")
    lines.append("---\n")

    for finding, fix in zip(findings, remediations):
        icon = _icon(finding.get("severity", ""))
        lines.append(f"## {icon} {finding['file']}:{finding['line']} — `{finding['issue']}`")
        lines.append(f"\n**Tool:** {finding['tool']} | **Severity:** {finding['severity']}\n")

        if finding.get("snippet"):
            lines.append("**Vulnerable code:**")
            lines.append(f"```\n{finding['snippet']}\n```\n")

        lines.append(f"**⚠️ Explanation:** {fix.get('explanation', 'N/A')}\n")
        lines.append(f"**🎯 Exploit scenario:** {fix.get('exploit_scenario', 'N/A')}\n")
        lines.append(f"**✅ Fix recommendation:** {fix.get('fix_recommendation', 'N/A')}\n")
        lines.append("**🛠️ Secure replacement:**")
        lines.append(f"```\n{fix.get('secure_code', 'N/A')}\n```\n")
        lines.append("---\n")

    report_text = "\n".join(lines)
    Path(out_path).write_text(report_text, encoding="utf-8")
    return out_path
