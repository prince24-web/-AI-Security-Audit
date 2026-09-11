"""
Runs Semgrep OSS against a target directory and returns raw JSON output.
Requires: pip install semgrep
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

from utils.logger import get_logger

log = get_logger(__name__)


def run_semgrep(target_dir: str, output_dir: str = "output/scans", config: str = "auto") -> dict:
    """
    config: semgrep ruleset to use. "auto" pulls from the semgrep.dev registry
    (needs internet). Pass a local path (e.g. "rules/basic.yml") to run fully
    offline with your own rules.
    """
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    out_path = Path(output_dir) / "semgrep_output.json"

    semgrep_cmd = shutil.which("semgrep")
    if not semgrep_cmd:
        for candidate in [
            Path(sys.prefix) / "Scripts" / "semgrep.exe",
            Path(sys.prefix) / "Scripts" / "semgrep",
            Path(sys.prefix) / "bin" / "semgrep",
        ]:
            if candidate.exists():
                semgrep_cmd = str(candidate)
                break
    if not semgrep_cmd:
        semgrep_cmd = "semgrep"

    log.info(f"Running Semgrep on {target_dir} (config={config}) ...")
    try:
        result = subprocess.run(
            [semgrep_cmd, f"--config={config}", "--json", "--quiet", target_dir],
            capture_output=True,
            text=True,
            timeout=600,
        )
    except FileNotFoundError:
        log.error("Semgrep is not installed or not on PATH. Run: pip install semgrep")
        return {"results": []}
    except subprocess.TimeoutExpired:
        log.error("Semgrep timed out after 10 minutes.")
        return {"results": []}

    if not result.stdout.strip():
        log.warning(f"Semgrep produced no output. stderr: {result.stderr[:500]}")
        return {"results": []}

    data = json.loads(result.stdout)
    out_path.write_text(json.dumps(data, indent=2), encoding="utf-8")
    log.info(f"Semgrep found {len(data.get('results', []))} raw findings.")
    return data
