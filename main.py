"""
AI Security Audit Pipeline — entry point.

Usage:
    python main.py /path/to/target/project [--min-severity MEDIUM] [--skip-ai]
"""
import argparse
import concurrent.futures
import sys

from dotenv import load_dotenv
load_dotenv()  # loads GEMINI_API_KEY (and other vars) from .env file

from scanners.semgrep import run_semgrep
from scanners.gitleaks import run_gitleaks
from scanners.dependency_audit import run_dependency_audit

from parsers.semgrep_parser import parse_semgrep
from parsers.gitleaks_parser import parse_gitleaks
from parsers.dependency_parser import parse_dependency_audit

from ai.gemini import get_remediation
from reports.report_generator import generate_report
from utils.logger import get_logger

log = get_logger("main")

SEVERITY_RANK = {"INFO": 0, "LOW": 1, "WARNING": 1, "MEDIUM": 2, "ERROR": 3, "HIGH": 3, "CRITICAL": 4}


def filter_by_severity(findings: list[dict], min_severity: str) -> list[dict]:
    threshold = SEVERITY_RANK.get(min_severity.upper(), 0)
    return [f for f in findings if SEVERITY_RANK.get(f["severity"].upper(), 0) >= threshold]


def deduplicate_findings(findings: list[dict]) -> list[dict]:
    """Remove exact duplicate findings (same tool + file + issue ID + snippet).

    pip-audit can emit the same CVE alias multiple times for the same package,
    which wastes Gemini quota and clutters the report.
    """
    seen: set = set()
    deduped: list[dict] = []
    for f in findings:
        key = (f.get("tool"), f.get("file"), f.get("issue"), f.get("snippet", ""))
        if key not in seen:
            seen.add(key)
            deduped.append(f)
    removed = len(findings) - len(deduped)
    if removed:
        log.info(f"Deduplicated {removed} duplicate finding(s). {len(deduped)} unique findings remain.")
    return deduped


def collect_findings(target_dir: str, semgrep_config: str = "auto") -> list[dict]:
    findings = []

    log.info("=== Stage 1/3: Semgrep (SAST) ===")
    findings += parse_semgrep(run_semgrep(target_dir, config=semgrep_config))

    log.info("=== Stage 2/3: Gitleaks (secrets) ===")
    findings += parse_gitleaks(run_gitleaks(target_dir))

    log.info("=== Stage 3/3: Dependency audit ===")
    findings += parse_dependency_audit(run_dependency_audit(target_dir))

    return findings


def get_remediations(findings: list[dict], max_workers: int = 1) -> list[dict]:
    log.info(f"Sending {len(findings)} findings to Gemini for remediation ...")
    remediations = [None] * len(findings)
    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as pool:
        future_to_idx = {pool.submit(get_remediation, f): i for i, f in enumerate(findings)}
        for future in concurrent.futures.as_completed(future_to_idx):
            idx = future_to_idx[future]
            remediations[idx] = future.result()
            log.info(f"  [{idx + 1}/{len(findings)}] remediation generated")
    return remediations


def audit(target_dir: str, min_severity: str = "LOW", skip_ai: bool = False, out_path: str = "output/reports/report.md", semgrep_config: str = "auto"):
    findings = collect_findings(target_dir, semgrep_config)
    log.info(f"Total raw findings before filtering: {len(findings)}")

    findings = filter_by_severity(findings, min_severity)
    log.info(f"Findings after severity filter (>= {min_severity}): {len(findings)}")

    findings = deduplicate_findings(findings)
    log.info(f"Unique findings to process: {len(findings)}")

    if not findings:
        log.info("No findings met the severity threshold. Nothing to report.")
        return None

    if skip_ai:
        remediations = [{
            "explanation": "(AI step skipped)",
            "exploit_scenario": "(AI step skipped)",
            "fix_recommendation": "(AI step skipped)",
            "secure_code": "(AI step skipped)",
        } for _ in findings]
    else:
        remediations = get_remediations(findings)

    path = generate_report(findings, remediations, out_path)
    log.info(f"Report written to {path}")
    return path


def main():
    parser = argparse.ArgumentParser(description="AI Security Audit Pipeline")
    parser.add_argument("target_dir", help="Path to the project directory to scan")
    parser.add_argument("--min-severity", default="LOW", help="Minimum severity to include (LOW, MEDIUM, HIGH, CRITICAL)")
    parser.add_argument("--skip-ai", action="store_true", help="Skip Gemini calls, just output raw findings (useful for testing scanners)")
    parser.add_argument("--out", default="output/reports/report.md", help="Output report path")
    parser.add_argument("--semgrep-config", default="auto", help="Semgrep ruleset: 'auto' (needs internet) or a local path like rules/basic.yml")
    args = parser.parse_args()

    result = audit(args.target_dir, args.min_severity, args.skip_ai, args.out, args.semgrep_config)
    sys.exit(0 if result else 1)


if __name__ == "__main__":
    main()
