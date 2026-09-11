REMEDIATION_PROMPT = """You are a senior application security engineer reviewing a finding \
from an automated scan of an AI-generated ("vibe-coded") application.

Finding details:
- Tool: {tool}
- File: {file}
- Line: {line}
- Issue ID: {issue}
- Severity: {severity}
- Scanner message: {message}
- Code snippet:
{snippet}

Respond ONLY with a valid JSON object (no markdown fences, no preamble) with exactly these keys:
- "explanation": plain-English description of what is wrong and why it matters (2-4 sentences)
- "exploit_scenario": a concrete, realistic way an attacker could exploit this (2-3 sentences)
- "fix_recommendation": the general best-practice fix (1-3 sentences)
- "secure_code": a corrected code snippet that replaces the vulnerable pattern shown above

If the snippet is too short or ambiguous to safely rewrite, still return your best-effort
secure_code with a comment explaining the assumption you made.
"""

BATCH_REMEDIATION_PROMPT = """You are a senior application security engineer reviewing findings from an automated scan of an application.

Below is a JSON list of security findings. For EACH finding in the input list, generate an actionable remediation object.
Respond ONLY with a valid JSON array of objects (no markdown fences, no preamble, exactly one JSON object per input finding in the SAME sequential order).

Each object in the JSON array MUST have these exact keys:
- "explanation": plain-English description of what is wrong and why it matters (2-4 sentences)
- "exploit_scenario": a concrete, realistic way an attacker could exploit this (2-3 sentences)
- "fix_recommendation": the general best-practice fix (1-3 sentences)
- "secure_code": a corrected code snippet that replaces the vulnerable pattern shown or upgrades the dependency

Input Findings:
{findings_json}
"""
