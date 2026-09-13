# 🎓 3-Minute Academic Defense Script & Examiner Guide
## AI Security Audit Pipeline for Vibe-Coded Applications

> **Total Presentation Time:** 3 Minutes (180 seconds)  
> **Pacing:** ~18 seconds per slide across 10 slides  
> **Strategy:** Speak with calm confidence, emphasize high-scoring technical keywords (AST, Shannon Entropy, SCA, OSV, Unified Schema, Prompt Batching, Exponential Backoff + Jitter, HITL), and let the minimalist visual slides do the heavy lifting.

---

### ⏱️ Time-Tracked Slide-by-Slide Script

```
0:00 ─── Slide 1: Title & Vision ────────────────────────────── (15s)
0:15 ─── Slide 2: The Problem: Vibe Coding Blindspots ────────── (15s)
0:30 ─── Slide 3: System Architecture (5-Stage Pipeline) ─────── (20s)
0:50 ─── Slide 4: Engine 1: Semgrep OSS (SAST) ──────────────── (18s)
1:08 ─── Slide 5: Engine 2: Gitleaks (Secret Detection) ─────── (18s)
1:26 ─── Slide 6: Engine 3: Dependency Auditing (SCA) ────────── (18s)
1:44 ─── Slide 7: Data Normalization & Deduplication ────────── (18s)
2:02 ─── Slide 8: AI Remediation Engine (Gemini 3.6 Flash) ───── (20s)
2:22 ─── Slide 9: Key Engineering Feat: The 50x Optimization ── (20s)
2:42 ─── Slide 10: Defense Q&A Highlights & Roadmap ──────────── (18s)
3:00 ─── FINISH & OPEN FOR QUESTIONS
```

---

### Slide 1: Title & Executive Summary (0:00 – 0:15)
- **Slide Headline:** AI Security Audit Pipeline for Vibe-Coded Applications
- **Verbal Script:**
  > "Good day, respected examiners. Today I present our **AI Security Audit Pipeline**—an automated, multi-engine security system engineered to safeguard 'vibe-coded' applications by bridging deterministic static security scanners with Google's Gemini 3.6 Flash to deliver actionable, verified code remediation."
- **Key Terminology:** *Deterministic Scanners, Multi-Engine, Automated Remediation, Gemini 3.6 Flash.*

---

### Slide 2: The Problem: Vibe Coding Blindspots (0:15 – 0:30)
- **Slide Headline:** The Problem: Security Blindspots of 'Vibe Coding'
- **Verbal Script:**
  > "Generative AI enables developers to chat full applications into existence in minutes. However, AI models frequently introduce critical vulnerabilities: SQL injection, dangerous shell execution, hardcoded API secrets, and outdated dependencies. Worse, traditional scanners produce thousands of lines of raw JSON, creating severe developer alert fatigue."
- **Key Terminology:** *Vibe Coding, Insecure AI Patterns, Hardcoded Secrets, Alert Fatigue.*

---

### Slide 3: System Architecture: The 5-Stage Pipeline (0:30 – 0:50)
- **Slide Headline:** System Architecture: The 5-Stage Pipeline
- **Verbal Script:**
  > "To solve this, we designed a deterministic 5-stage Directed Acyclic Graph:  
  > 1. Multi-engine scanner ingestion.  
  > 2. Normalization of divergent outputs into a unified schema.  
  > 3. Noise triage and tuple-based deduplication.  
  > 4. Batched AI remediation via Gemini 3.6 Flash.  
  > And 5, synthesizing structured Markdown reports with side-by-side secure code diffs."
- **Key Terminology:** *Directed Acyclic Graph (DAG), Multi-Engine Ingestion, Unified Schema, Report Synthesis.*

---

### Slide 4: Engine 1: Semgrep OSS (SAST) (0:50 – 1:08)
- **Slide Headline:** Engine 1: Semgrep OSS (Static Application Security Testing)
- **Verbal Script:**
  > "Our primary SAST engine is Semgrep OSS. Unlike naive regular expressions that simply match character strings, Semgrep parses code into an **Abstract Syntax Tree (AST)**. This gives it semantic awareness of control flow and variable dataflow, catching injection sinks without false alarms from comments or strings."
- **Key Terminology:** *SAST, Abstract Syntax Tree (AST), Semantic Analysis, Data Sinks.*

---

### Slide 5: Engine 2: Gitleaks (Secret Detection) (1:08 – 1:26)
- **Slide Headline:** Engine 2: Gitleaks (Secret & Credential Detection)
- **Verbal Script:**
  > "For exposed credentials, we integrate Gitleaks. Rather than relying on simple grep, Gitleaks scans git commits, working source trees, and `.env` files to flag high-entropy tokens and API keys. As illustrated on the slide, it intercepts exposed secrets like OpenAI API keys while safely passing regular configuration variables before code reaches GitHub."
- **Key Terminology:** *Secret Detection, Pre-Commit Blocker, High-Entropy Tokens, Regex Signatures.*

---

### Slide 6: Engine 3: Dependency Auditing (SCA) (1:26 – 1:44)
- **Slide Headline:** Engine 3: Dependency Auditing (Software Composition Analysis)
- **Verbal Script:**
  > "Third-party libraries represent major attack surfaces in AI-generated software. Our Software Composition Analysis engine inspects lockfiles like `requirements.txt` and queries the **Open Source Vulnerabilities (OSV)** and PyPA databases to flag known Common Vulnerabilities and Exposures (CVEs) before deployment."
- **Key Terminology:** *SCA (Software Composition Analysis), OSV Database, PyPA, CVE.*

---

### Slide 7: Data Normalization & Deduplication (1:44 – 2:02)
- **Slide Headline:** Data Normalization & Triage Layer
- **Verbal Script:**
  > "Because security tools output incompatible data formats, we developed a normalization layer mapping all alerts into a 7-field **Unified Finding Schema**. We apply monotonic severity filtering from Low to Critical, and prune duplicate CVE alerts using tuple hashing `(tool, file, issue, snippet)` to prevent wasted tokens and alert fatigue."
- **Key Terminology:** *Unified Finding Schema, Monotonic Severity Ranking, Tuple Hashing.*

---

### Slide 8: AI Remediation Engine (Gemini 3.6 Flash) (2:02 – 2:22)
- **Slide Headline:** AI Remediation Engine (Google Gemini 3.6 Flash)
- **Verbal Script:**
  > "Cleaned findings are passed to Gemini 3.6 Flash with an enforced 4-key JSON schema: plain-English explanation, real-world exploit scenario, fix recommendation, and secure replacement code. Crucially, our architecture adheres to **Human-in-the-Loop** safety: the deterministic scanner is the ground truth, and the AI acts as an expert decision-support copilot."
- **Key Terminology:** *Structured JSON Output, Exploit Scenario Modeling, Human-in-the-Loop (HITL).*

---

### Slide 9: Key Engineering Feat: The 50x Optimization (2:22 – 2:42)
- **Slide Headline:** Key Engineering Feat: 50x Pipeline Speedup
- **Verbal Script:**
  > "In early testing, sequential API calls and naive 65-second sleep retries caused audits to take nearly 10 minutes. We engineered a **50x speedup** by batching all findings into a single structured prompt and replacing naive sleeps with **exponential backoff with randomized jitter**. Audit time dropped from 9.5 minutes to 10 seconds, while slashing API quota usage by 93%."
- **Key Terminology:** *Prompt Batching, Exponential Backoff with Jitter, 50x Latency Reduction, Quota Optimization.*

---

### Slide 10: Generated Audit Report with AI Remediation (2:42 – 3:00)
- **Slide Headline:** Generated Audit Report with AI Remediation (`output/reports/report_with_ai.md`)
- **Verbal Script:**
  > "Finally, here is the actual deliverable produced by our pipeline. For every raw alert—such as this SQL injection vulnerability in `test_project/app.py`—Gemini 3.6 Flash generates a clear explanation, an actionable exploit scenario, and a copy-paste secure replacement using parameterized queries. The deterministic scanners guarantee zero false hallucination of security flaws, while the AI acts as an expert copilot. Thank you, and I welcome your questions."
- **Key Terminology:** *Live Report Artifact, Exploit Modeling, Parameterized Query Replacement, Human-in-the-Loop.*

---

## 🎯 Top 6 Likely Examiner Questions & Instant High-Scoring Answers

### 1. "What is the difference between SAST, DAST, and SCA?"
> **Answer:** "Our pipeline implements **SAST** (via Semgrep) to analyze source code syntax trees without execution, and **SCA** (via pip-audit) to inspect third-party manifests against CVE databases. **DAST** tests running applications externally via live HTTP payloads, which is documented as our next phase in `ROADMAP.md`."

### 2. "Why use Semgrep instead of standard regular expressions or grep?"
> **Answer:** "Regular expressions only match character sequences and lack programming grammar awareness, generating massive false positives in comments and missing split-line variables. Semgrep constructs an **Abstract Syntax Tree (AST)**, recognizing true semantic control flow and dangerous data sinks."

### 3. "How do you prevent the LLM from hallucinating insecure replacement code?"
> **Answer:** "We enforce a **Human-in-the-Loop** model. The deterministic security scanners are the immutable source of truth. The LLM acts solely as a decision-support copilot providing an initial patch and threat scenario for the developer to review and test before merging."

### 4. "Is this pipeline an AI Agent?"
> **Answer:** "In strict software engineering terms, it is an **AI-Augmented Deterministic Pipeline (DAG)**, not an autonomous agent. A true agent possesses an autonomous sense-reason-act loop. However, our modular architecture is designed so an agentic verification loop can be plugged in directly."

### 5. "How does Gitleaks avoid flagging harmless strings like 'password'?"
> **Answer:** "It computes **Shannon Entropy**, calculating the mathematical randomness of characters. True cryptographic tokens, API keys, and hashes have substantially higher entropy than ordinary English words, enabling high-precision secret detection."

### 6. "What security risks exist when executing scanners via Python subprocess?"
> **Answer:** "Running subprocesses on the host poses risks if a malicious package executes code on install. That is why our project includes `docker/runner.py`, allowing scanners to execute inside unprivileged, ephemeral containers with the source mounted read-only."
