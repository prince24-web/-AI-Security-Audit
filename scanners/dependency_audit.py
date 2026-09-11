"""
Runs native dependency auditors depending on which manifest files exist
in the target project: pip-audit, npm audit, cargo audit.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

from utils.logger import get_logger

log = get_logger(__name__)


def run_pip_audit(target_dir: str) -> dict:
    req_file = Path(target_dir) / "requirements.txt"
    if not req_file.exists():
        return {}

    pip_audit_cmd = shutil.which("pip-audit")
    if not pip_audit_cmd:
        for candidate in [
            Path(sys.prefix) / "Scripts" / "pip-audit.exe",
            Path(sys.prefix) / "Scripts" / "pip-audit",
            Path(sys.prefix) / "bin" / "pip-audit",
        ]:
            if candidate.exists():
                pip_audit_cmd = str(candidate)
                break
    if not pip_audit_cmd:
        pip_audit_cmd = "pip-audit"

    log.info("Running pip-audit ...")
    try:
        result = subprocess.run(
            [pip_audit_cmd, "-r", str(req_file), "-f", "json"],
            capture_output=True, text=True, timeout=300,
        )
    except FileNotFoundError:
        log.error("pip-audit is not installed. Run: pip install pip-audit")
        return {}
    if not result.stdout.strip():
        return {}
    return json.loads(result.stdout)


def run_npm_audit(target_dir: str) -> dict:
    pkg_file = Path(target_dir) / "package.json"
    if not pkg_file.exists():
        return {}
    log.info("Running npm audit ...")
    try:
        result = subprocess.run(
            ["npm", "audit", "--json"],
            capture_output=True, text=True, timeout=300, cwd=target_dir,
        )
    except FileNotFoundError:
        log.error("npm is not installed or not on PATH.")
        return {}
    if not result.stdout.strip():
        return {}
    return json.loads(result.stdout)


def run_cargo_audit(target_dir: str) -> dict:
    cargo_file = Path(target_dir) / "Cargo.toml"
    if not cargo_file.exists():
        return {}
    log.info("Running cargo audit ...")
    try:
        result = subprocess.run(
            ["cargo", "audit", "--json"],
            capture_output=True, text=True, timeout=300, cwd=target_dir,
        )
    except FileNotFoundError:
        log.error("cargo-audit is not installed. Run: cargo install cargo-audit")
        return {}
    if not result.stdout.strip():
        return {}
    return json.loads(result.stdout)


def run_dependency_audit(target_dir: str) -> dict:
    """Runs whichever auditors apply based on manifest files present."""
    return {
        "pip_audit": run_pip_audit(target_dir),
        "npm_audit": run_npm_audit(target_dir),
        "cargo_audit": run_cargo_audit(target_dir),
    }
