"""
Runs Gitleaks against a target directory to find exposed secrets.
Requires: gitleaks binary installed (https://github.com/gitleaks/gitleaks#installing)
"""
import json
import subprocess
from pathlib import Path

from utils.logger import get_logger

log = get_logger(__name__)


def run_gitleaks(target_dir: str, output_dir: str = "output/scans") -> dict:
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    out_path = Path(output_dir) / "gitleaks_output.json"

    log.info(f"Running Gitleaks on {target_dir} ...")
    try:
        subprocess.run(
            [
                "gitleaks", "detect",
                "--source", target_dir,
                "--report-format", "json",
                "--report-path", str(out_path),
                "--no-git",
                "--exit-code", "0",
            ],
            capture_output=True,
            text=True,
            timeout=300,
        )
    except FileNotFoundError:
        log.error("Gitleaks is not installed or not on PATH.")
        return {"findings": []}
    except subprocess.TimeoutExpired:
        log.error("Gitleaks timed out after 5 minutes.")
        return {"findings": []}

    if not out_path.exists() or not out_path.read_text().strip():
        log.info("Gitleaks found no secrets.")
        return {"findings": []}

    data = json.loads(out_path.read_text())
    # gitleaks report is a raw list, normalize into a dict
    findings = data if isinstance(data, list) else data.get("findings", [])
    log.info(f"Gitleaks found {len(findings)} raw findings.")
    return {"findings": findings}
