"""Normalizes raw Semgrep JSON into the common finding shape."""
from pathlib import Path


def _read_snippet_from_file(file_path: str, start_line: int, end_line: int) -> str:
    """
    Newer Semgrep OSS versions return "requires login" instead of the actual
    code in extra.lines unless you're authenticated with Semgrep AppSec
    Platform. We work around this by reading the lines directly from disk
    ourselves, since we already have the file path and line numbers.
    """
    try:
        lines = Path(file_path).read_text(encoding="utf-8", errors="ignore").splitlines()
        start = max(start_line - 1, 0)
        end = min(end_line, len(lines))
        return "\n".join(lines[start:end]).strip()
    except Exception:
        return "(snippet unavailable)"


def parse_semgrep(raw: dict) -> list[dict]:
    findings = []
    for r in raw.get("results", []):
        extra = r.get("extra", {})
        file_path = r.get("path", "unknown")
        start_line = r.get("start", {}).get("line", 0)
        end_line = r.get("end", {}).get("line", start_line)

        raw_snippet = extra.get("lines", "").strip()
        snippet = raw_snippet if raw_snippet and raw_snippet != "requires login" \
            else _read_snippet_from_file(file_path, start_line, end_line)

        findings.append({
            "tool": "semgrep",
            "file": file_path,
            "line": start_line,
            "issue": r.get("check_id", "unknown-check"),
            "severity": extra.get("severity", "INFO"),
            "message": extra.get("message", ""),
            "snippet": snippet,
        })
    return findings
