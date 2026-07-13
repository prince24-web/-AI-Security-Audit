# Security Audit — Prototype → Production System

**Status:** Prototype validated. This doc defines the target architecture for the productized version.
**Goal:** Auto-run security scans on every git commit, show results on a user dashboard, keep infra cost near-zero.

---

## 1. What we have today (prototype)

- A local pipeline: **Semgrep** (SAST) + **pip-audit** (dependency CVEs) + **Gemini 2.5 Flash** (turns raw findings into a human-readable remediation report).
- Output: a single `report.md` file per scan, generated manually.
- Runs on-demand, on one machine, not connected to GitHub or any dashboard.

## 2. What we're building

A system where:
1. A user connects their GitHub repo.
2. Every `git push` automatically triggers a full scan.
3. The scan produces the same `report.md` format we already have.
4. The report is stored cheaply and shows up on the user's dashboard.
5. The user can view it inline or download the raw `.md` file — no bloated database needed.

---

## 3. High-level flow

```
Developer pushes code
        │
        ▼
GitHub Actions runs Semgrep + pip-audit + Gemini
        │
        ▼
report.md generated
        │
        ▼
Uploaded to Supabase Storage (raw file)
        │
        ▼
Metadata (not the file) POSTed to our Next.js API
        │
        ▼
Row written to Supabase Postgres
        │
        ▼
Dashboard reads metadata → renders summary cards
        │
        ▼
User clicks "View" (renders md inline) or "Download" (signed URL to raw file)
```

**Key principle:** all the *expensive* work (scanning + AI report generation) runs for free inside GitHub's own CI runners. Our servers only ever handle small metadata payloads — never the scanning itself.

---

## 4. Component breakdown

### 4.1 CI trigger — GitHub Actions

Runs on every push to `main` (and optionally on PRs). Responsibilities:
- Install deps, run Semgrep + pip-audit
- Feed raw findings to Gemini to generate `report.md`
- Upload `report.md` directly to Supabase Storage
- POST lightweight metadata to our API (repo name, commit SHA, severity counts, storage URL)

```yaml
# .github/workflows/security-audit.yml
on:
  push:
    branches: [main]
  pull_request:

jobs:
  audit:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Run Monarch audit
        run: |
          pip install -r requirements.txt
          python monarch_audit.py --repo . --output report.md
      - name: Send report to backend
        run: |
          curl -X POST https://monarch-app.vercel.app/api/reports \
            -H "Authorization: Bearer ${{ secrets.MONARCH_API_KEY }}" \
            -F "report=@report.md" \
            -F "repo=${{ github.repository }}" \
            -F "commit=${{ github.sha }}"
```

Cost: **$0** — GitHub Actions free tier covers this easily for public/small private repos.

### 4.2 Frontend + Backend — Next.js on Vercel

One repo, one deploy. No separate FastAPI/Railway service.

```
/app
  /api/reports/route.ts        → POST: receives report metadata + file from Action
  /api/reports/[id]/route.ts   → GET: returns signed download URL for one report
  /dashboard/page.tsx           → list of scans, severity summary cards
  /dashboard/[id]/page.tsx      → single report, rendered inline (react-markdown)
```

- API routes are stateless and short-lived — a good match for Vercel serverless functions.
- No long-running scan logic ever touches Vercel; it just receives finished results.

Cost: **$0** on Hobby tier at this stage.

### 4.3 Storage — Supabase Storage

- Stores the raw `report.md` per scan (path pattern: `{repo}/{commit_sha}.md`).
- This is the "save money on database" piece: we don't store report *content* in Postgres, only a pointer to it.
- Download button on the dashboard = signed URL straight to this file. Server doesn't touch file bytes after upload.

Cost: near-zero at thousands of reports (markdown files are tiny).

### 4.4 Database — Supabase Postgres

Stores **metadata only**, not report content:

```sql
CREATE TABLE reports (
  id UUID PRIMARY KEY,
  repo TEXT,
  commit_sha TEXT,
  created_at TIMESTAMP,
  storage_url TEXT,        -- pointer to the .md file in Supabase Storage
  findings_count INT,
  severity_summary JSONB   -- {"high": 3, "medium": 5, "low": 2}
);
```

- `severity_summary` is extracted with a cheap regex/parse pass over the markdown before storing — this is what powers the dashboard's summary cards without re-parsing the whole file every page load.

### 4.5 Auth — Supabase Auth

- Handles user accounts + repo-to-user mapping so each user only sees their own reports.
- Same provider as storage/DB — one less service to wire up and monitor.

---

## 5. Why these choices (in case it comes up in team discussion)

| Decision | Reasoning |
|---|---|
| GitHub Actions runs the scan, not our servers | Free compute, no infra to scale as usage grows, API keys stay scoped to CI secrets |
| Next.js instead of FastAPI + separate frontend | Backend workload here is just "receive metadata, serve pages" — doesn't need a dedicated always-on server |
| Supabase over building custom DB/storage/auth | One free-tier bundle instead of three separate services; already familiar from past projects |
| MD file as source of truth, not stored in DB rows | Keeps Postgres small and cheap; DB only stores what's needed to *render* the dashboard, not full report text |

---

## 6. Known limitation to flag early

Vercel Hobby plan serverless functions are stateless with short timeouts, and cron jobs are limited to 1/day. This is fine for our current design because GitHub Actions *pushes* results to us — we never need to poll GitHub. 

**Only matters later if:** we add a "re-scan on demand" button. That would need to trigger a GitHub Actions workflow dispatch (not run inside our Vercel function), same pattern as the automatic trigger.

---

## 7. Suggested build order

1. **GitHub Action** — get the scan running automatically on push, still writing `report.md` locally in CI (no upload yet). Confirm output matches prototype quality.
2. **Supabase setup** — Storage bucket + Postgres table + Auth, wire up the Action to upload `report.md` and POST metadata.
3. **Next.js API routes** — receive metadata, write to DB, generate signed download URLs.
4. **Dashboard UI** — list view with severity summary cards, single-report view with `react-markdown` for inline rendering, download button.
5. **Repo connection flow** — let a user link their GitHub repo and auto-install the Action (this is the "GitHub App" step — can come after the core loop works end-to-end for one hardcoded repo).

---

## 8. Open questions for the team

- Do we render every report inline by default, or download-only until a user clicks "view"? (Affects whether we ship `react-markdown` in the initial build.)
- Do PRs get scanned too, or just pushes to `main`? (Affects whether we need PR-comment integration later.)
- Report retention — keep every scan forever, or prune after N days/scans per repo to control Storage growth?
