"""
Sends normalized findings to Gemini 2.5 Flash and gets back structured remediation.
Requires: pip install google-genai
Requires env var: GEMINI_API_KEY
"""
import json
import os
import random
import re
import time

from google import genai

from ai.prompts import BATCH_REMEDIATION_PROMPT, REMEDIATION_PROMPT
from utils.logger import get_logger

log = get_logger(__name__)

client = None


def _get_client():
    global client
    if client is not None:
        return client
    from dotenv import load_dotenv
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "GEMINI_API_KEY environment variable is not set. "
            "Get a key at https://aistudio.google.com/apikey"
        )
    client = genai.Client(api_key=api_key)
    return client


def _clean_json_response(text: str):
    text = text.strip()
    if text.startswith("```"):
        lines = text.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].startswith("```"):
            lines = lines[:-1]
        text = "\n".join(lines).strip()
    
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        first_bracket = min([i for i in [text.find("["), text.find("{")] if i != -1], default=-1)
        last_bracket = max(text.rfind("]"), text.rfind("}"))
        if first_bracket != -1 and last_bracket != -1 and last_bracket > first_bracket:
            return json.loads(text[first_bracket : last_bracket + 1])
        raise


def _parse_retry_delay(exc: Exception, attempt: int = 1) -> float:
    """Extracts retryDelay from error or applies exponential backoff with jitter."""
    match = re.search(r"'retryDelay':\s*'([\d.]+)s'", str(exc))
    if match:
        return float(match.group(1)) + 1.0
    delay = (2.0 ** attempt) + random.uniform(0.2, 1.0)
    return min(delay, 25.0)


def get_remediation(finding: dict, retries: int = 3) -> dict:
    """Calls Gemini for a single finding and returns structured remediation."""
    client = _get_client()

    prompt = REMEDIATION_PROMPT.format(
        tool=finding.get("tool", "unknown"),
        file=finding.get("file", "unknown"),
        line=finding.get("line", 0),
        issue=finding.get("issue", "unknown"),
        severity=finding.get("severity", "unknown"),
        message=finding.get("message", ""),
        snippet=finding.get("snippet", "") or "(no snippet available)",
    )

    last_error = None
    for attempt in range(1, retries + 1):
        try:
            model_name = os.environ.get("GEMINI_MODEL", "gemini-3.6-flash")
            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
            )
            return _clean_json_response(response.text)
        except Exception as e:
            last_error = e
            log.warning(f"Gemini call failed (attempt {attempt}/{retries}): {e}")
            wait = _parse_retry_delay(e, attempt)
            log.info(f"  Waiting {wait:.1f}s before retry ...")
            time.sleep(wait)

    log.error(f"Giving up on finding {finding.get('issue')} after {retries} attempts.")
    return {
        "explanation": "AI remediation could not be generated (API quota exceeded or error).",
        "exploit_scenario": "N/A",
        "fix_recommendation": "Review manually.",
        "secure_code": "# Could not generate: API quota exceeded. Re-run the pipeline later.",
    }


def get_batch_remediations(findings: list[dict], batch_size: int = 15, retries: int = 3) -> list[dict]:
    """Batches multiple findings into single Gemini calls for dramatic speedup."""
    if not findings:
        return []

    client = _get_client()
    model_name = os.environ.get("GEMINI_MODEL", "gemini-3.6-flash")
    all_remediations = []

    for i in range(0, len(findings), batch_size):
        chunk = findings[i : i + batch_size]
        log.info(f"Processing batch of {len(chunk)} findings with Gemini ({model_name}) ...")

        compact_chunk = [
            {
                "index": idx,
                "tool": f.get("tool", "unknown"),
                "file": f.get("file", "unknown"),
                "line": f.get("line", 0),
                "issue": f.get("issue", "unknown"),
                "severity": f.get("severity", "unknown"),
                "message": f.get("message", ""),
                "snippet": f.get("snippet", "") or "(no snippet available)",
            }
            for idx, f in enumerate(chunk)
        ]

        prompt = BATCH_REMEDIATION_PROMPT.format(findings_json=json.dumps(compact_chunk, indent=2))
        chunk_results = None

        for attempt in range(1, retries + 1):
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                )
                parsed = _clean_json_response(response.text)
                if isinstance(parsed, list) and len(parsed) == len(chunk):
                    chunk_results = parsed
                    log.info(f"  Successfully remediated all {len(chunk)} findings in batch.")
                    break
                elif isinstance(parsed, list):
                    log.warning(f"Batch returned {len(parsed)} items for {len(chunk)} findings; padding missing.")
                    while len(parsed) < len(chunk):
                        parsed.append(get_remediation(chunk[len(parsed)]))
                    chunk_results = parsed[: len(chunk)]
                    break
            except Exception as e:
                log.warning(f"Gemini batch call failed (attempt {attempt}/{retries}): {e}")
                wait = _parse_retry_delay(e, attempt)
                log.info(f"  Waiting {wait:.1f}s before retry ...")
                time.sleep(wait)

        if chunk_results is None:
            log.warning("Batch failed; falling back to individual calls for this batch.")
            chunk_results = [get_remediation(f) for f in chunk]

        all_remediations.extend(chunk_results)

    return all_remediations
