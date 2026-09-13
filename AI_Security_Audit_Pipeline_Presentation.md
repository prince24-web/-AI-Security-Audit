# AI Security Audit Pipeline — Presentation Script

## Slide 1 — Introduction

Good day, respected examiners.

Today, I’ll be presenting our AI Security Audit Pipeline. It is an automated system that helps find and fix security problems in applications, especially applications built using AI-assisted coding, commonly known as “vibe coding.”

Our system uses different security scanning tools together with Google’s Gemini AI to identify vulnerabilities, explain what went wrong, and suggest ways to fix the code.

---

## Slide 2 — The Problem

Generative AI has made software development much faster. Developers can now describe an application they want, and AI can generate most of the code within minutes.

But there is a problem. AI-generated code can contain serious security vulnerabilities, such as SQL injection, unsafe commands, exposed API keys, and outdated dependencies.

And even when we use traditional security scanners to find these problems, they can produce a lot of technical output that is difficult for developers to understand and act on.

---

## Slide 3 — Our Solution / Five-Stage Pipeline

To solve this problem, we designed our system as a five-stage process.

First, it collects results from different security scanning tools.

Second, it converts all those results into the same format so they can be processed together.

Third, it removes unnecessary or repeated findings, so the system focuses only on the important security issues.

Fourth, it sends the relevant issues to Gemini AI in batches. Gemini then analyzes the vulnerabilities and suggests how to fix them.

Finally, the system generates a structured Markdown report that shows the security issues and the recommended code changes side by side.

---

## Slide 4 — SAST with Semgrep

Our main security scanning tool is Semgrep OSS.

Unlike simple methods that just search for specific words or patterns in the code, Semgrep actually understands the structure of the code by analyzing how the code is written and how different parts of it are connected.

This allows it to detect security problems, such as unsafe inputs being used in dangerous parts of the application, while avoiding unnecessary alerts from things like comments or ordinary text.

**Key point:** Regular expressions search for text, while Semgrep understands code structure.

---

## Slide 5 — Secret Detection with Gitleaks

For detecting exposed passwords, API keys, and other sensitive credentials, we use Gitleaks.

Gitleaks does more than just search for common words like “password” or “API key.” It also uses known patterns from different service providers and measures how random a piece of text is using something called Shannon Entropy.

This helps it identify secret keys and tokens that may look random and would be difficult to detect using simple pattern matching alone.

**Key point:** Gitleaks looks for known secret patterns and also checks how random the text is. Highly random strings can be a sign of a secret key or token.

---

## Slide 6 — Dependency Security

Third-party libraries can create major security risks in AI-generated applications.

To address this, our Software Composition Analysis tool checks the libraries and packages used by the application, such as those listed in requirements.txt.

It then checks these packages against vulnerability databases, such as the OSV and PyPA databases, to find known security vulnerabilities before the application is deployed.

**Key point:** We check the libraries our application depends on and compare them with known vulnerabilities before deployment.

---

## Slide 7 — Normalization and Deduplication

Since our security tools produce results in different formats, we created a normalization layer that converts all the findings into one standard format with seven fields.

We then filter the findings based on their severity, from Low to Critical, so we can focus on the most important issues.

Finally, we remove duplicate findings using a hashing method. This prevents the system from processing the same vulnerability multiple times, which saves AI tokens and reduces unnecessary alerts.

**Key point:** Different tools give us different outputs, so we convert everything into one format, prioritize the serious issues, and remove duplicates before sending the findings to the AI.

---

## Slide 8 — AI Remediation with Gemini

After cleaning and organizing the security findings, we send them to Gemini AI for further analysis.

We require Gemini to return four specific things:

1. A simple explanation of the problem.
2. An example of how the vulnerability could be exploited.
3. A recommendation for fixing it.
4. Secure replacement code.

An important part of our system is that the AI does not make the final security decision. The security scanners remain the source of truth, while the AI acts as an assistant that helps developers understand the problems and decide how to fix them.

**Key point:** The scanner finds the vulnerability; the AI explains it and helps fix it.

---

## Slide 9 — Human-in-the-Loop Safety

Our architecture follows a Human-in-the-Loop approach.

The deterministic security scanners are treated as the ground truth. Gemini does not replace the scanners or make independent security decisions.

Instead, Gemini acts as a decision-support assistant. It explains the findings, provides an exploit scenario, recommends a fix, and generates secure replacement code.

This means the developer remains in control of the final decision.

---

## Slide 10 — Final Outcome

The final result is a security report that is easier for developers to understand and act on.

Instead of receiving thousands of lines of raw scanner output, developers receive prioritized security findings with clear explanations, possible exploit scenarios, recommended fixes, and secure replacement code.

Overall, our system combines traditional security tools with AI to make security auditing faster, clearer, and more practical for AI-generated applications.

Thank you.
