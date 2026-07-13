"""
Sends normalized findings to Gemini 2.5 Flash and gets back structured remediation.
Requires: pip install google-genai
Requires env var: GEMINI_API_KEY
"""
import json
import os
import re
import time

from google import genai

from ai.prompts import REMEDIATION_PROMPT
from utils.logger import get_logger

log = get_logger(__name__)

client = None


def _get_client():
    global client
    if client is not None:
        return client
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "GEMINI_API_KEY environment variable is not set. "
            "Get a key at https://aistudio.google.com/apikey"
        )
    client = genai.Client(api_key=api_key)
    return client


def _clean_json_response(text: str) -> dict:
    text = text.strip()
    if text.startswith("```"):
        text = text.strip("`")
        if text.startswith("json"):
            text = text[4:]
    text = text.strip()
    return json.loads(text)


def _parse_retry_delay(exc: Exception, default: float = 65.0) -> float:
    """Extracts the retryDelay (in seconds) from a Gemini 429 error, or returns a safe default."""
    match = re.search(r"'retryDelay':\s*'([\d.]+)s'", str(exc))
    if match:
        return float(match.group(1)) + 3  # honour the API's requested delay + small buffer
    return default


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
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
            )
            return _clean_json_response(response.text)
        except Exception as e:
            last_error = e
            log.warning(f"Gemini call failed (attempt {attempt}/{retries}): {e}")
            wait = _parse_retry_delay(e)
            log.info(f"  Waiting {wait:.1f}s before retry ...")
            time.sleep(wait)

    log.error(f"Giving up on finding {finding.get('issue')} after {retries} attempts.")
    return {
        "explanation": "AI remediation could not be generated (API quota exceeded or error).",
        "exploit_scenario": "N/A",
        "fix_recommendation": "Review manually.",
        "secure_code": "# Could not generate: API quota exceeded. Re-run the pipeline later.",
    }
