# Meeting Action Studio

**Evidence-backed meeting intelligence for business workflows.**

Meeting Action Studio is a functional, AI-assisted proof of concept that transforms an English meeting transcript into a reviewable summary, action candidates, decisions, risks and open questions. It retains the exact source evidence for each finding, extracts explicit owners and deadlines, and exports human-approved records. It is not a commercial client deployment or a finished production system.

## Quick start (Windows PowerShell)

Install Python 3.12 first if necessary (`winget install -e --id Python.Python.3.12`). Open the folder containing `server.py`, then run:

```powershell
py -3.12 -m venv .venv312; if ($LASTEXITCODE -eq 0) { .\.venv312\Scripts\python.exe -m pip install --only-binary=:all: -r requirements.txt; if ($LASTEXITCODE -eq 0) { .\.venv312\Scripts\python.exe server.py } }
```

Open **http://127.0.0.1:8000**. Click **Load synthetic sample** and **Analyze transcript**. No API key or database is required. The pinned scikit-learn dependency is installed from a binary wheel; the command never starts the server after a failed install. For subsequent runs: `.\.venv312\Scripts\python.exe server.py`.

Linux/macOS (Python 3.12):

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install --only-binary=:all: -r requirements.txt
.venv/bin/python server.py
```

## What it does

- Dark split-pane workbench with line-numbered transcript editor, analysis console, responsive layout and keyboard-accessible review controls.
- Local TF-IDF word/character n-grams and logistic regression classifier, complemented by explicit evidence rules for commitments, decisions, risks and questions.
- Three summary formats (Executive, Detailed, Quick takeaways) with locally composed, evidence-linked narrative drafts; the original TF-IDF extractive evidence cards remain reviewable. Optional Groq generates abstractive drafts with structural source-ID checks, not semantic fact verification.
- Owner and deadline phrase extraction with null for unsupported fields; timestamped speaker parsing; relative dates are preserved rather than guessed.
- Explicit safeguards for common negative commitments, hypothetical statements, tentative suggestions and approval dependencies. This is not a general negation or reasoning system.
- Optional Groq classification, gated by explicit consent and exact source-line validation. Review records use exact source quotations; optional narrative drafts are separate, unapproved and may contain errors. If the optional narrative is missing or malformed, local synthesis is used.
- Approve/reject/undo; editable action metadata; edits require reapproval. Only approved findings enter JSON exports; CSV exports only approved actions and neutralizes common formula prefixes.

## Summary workflow

After analyzing a transcript, choose Executive, Detailed or Quick takeaways. Each block exposes clickable source IDs. The `.txt` summary download is explicitly labeled an unreviewed draft, and reflects the initial machine analysis rather than subsequent human edits. The existing approved-only JSON and action CSV exports are unchanged. Neither source-ID validity nor correct classification guarantees narrative accuracy. Review every claim before use. Local executive view covers selected discussion context, up to five decisions and risks, and action counts plus three example tasks; detailed view covers all extracted findings and nontrivial unclassified source turns. For long meetings, the quick view highlights the first candidate per category rather than claiming to identify the most important issue.

## Architecture

```text
Browser (HTML, CSS, vanilla JS)
      | POST /api/analyze
Python HTTP service -> validation / line parsing
      |                         |
Local pipeline              Optional Groq
TF-IDF + LR + rules         consent + evidence validation
      |                         |
      +--> structured evidence records <--+
                  |
       Human review / correction
                  |
           Approved CSV / JSON
```

| File | Responsibility |
| --- | --- |
| `app/training.py` | 169 hand-authored synthetic training examples; disjoint 25-example classifier holdout |
| `app/engine.py` | Parsing, rule/ML classification, summary selection, attribution, provider validation |
| `app/summarize.py` | Three evidence-linked narrative formats; optional remote narrative structural validation |
| `server.py` | HTTP routes, request limits, headers, local or remote engine selection |
| `static/` | Responsive interface, review state, exports |
| `tests/` | Original tests, regression suite, optional Chromium smoke test |
| `examples/` | Fictional transcripts, recorded outputs, reproducible evaluation, technical case study |
| `Dockerfile`, `render.yaml` | Python 3.12 non-root container and public demo configuration |

## API

`GET /api/health` returns readiness and available analysis modes. `GET /api/example` returns the bundled fictional transcript.

`POST /api/analyze` accepts JSON. Example:

```json
{"transcript":"Omar: I will send notes by Friday.","mode":"local","consent":false}
```

Schema 1.1 returns a `summary_views` object with `method`, `review_status` and three arrays (`executive`, `detailed`, `quick`) of `{title,text,source_ids}` blocks. Original summary/actions/decisions/risks/questions arrays retain exact source text, source_id, speaker, optional owner/deadline, review status and classification metadata. ML scores are not calibrated probabilities; rule-driven items are marked separately. Max 40,000 characters / 300 nonempty lines. No database or transcript storage is implemented. Server processes the transcript in memory; local mode does not call external AI. A hosted server still receives the transcript. Never submit confidential or unauthorized material to the public demo.

## Testing and reproducible evidence

```powershell
.\.venv312\Scripts\python.exe -m unittest discover -s tests -v
.\.venv312\Scripts\python.exe server.py --evaluate
```

- 32/32 Python unit, HTTP, regression and summary test methods passed in the build environment, including 10 new summary-specific tests.
- 25/25 previously identified synthetic regression cases pass classification and expected action metadata after the fixes. These were used for development and are **not independent accuracy evidence**. Before the changes, 21/25 labels were correct, with four additional metadata failures.
- Raw ML classifier: 24/25 (96%) on the small disjoint synthetic holdout; this metric excludes rule overrides and does not represent real meetings.
- A separate 21-line synthetic example now returns 7 actions, 4 decisions, 5 risks and 0 questions, matching the chosen expected source IDs; it was also used in development.
- JS syntax check passed. Browser smoke test blocked by the build environment's administrator browser policy. Run it locally before sharing: install `playwright`, run `python -m playwright install chromium`, start `python server.py --port 8765` in a separate terminal, then `python tests/browser_smoke.py` using the same virtual environment.
- Groq live API, Docker image build and actual hosted deployment have not been verified. Mock provider transport and narrative validation tests passed.

Detailed evidence: `examples/unit-test-results.txt`, `examples/regression-results.json`, `examples/model-evaluation.json` and `examples/client-integration-analysis.json`.

## Public demo on Render

1. Create a new GitHub repository and push this folder, not the virtual environment. `.gitignore` excludes environment and secret files.
2. Go to https://dashboard.render.com/blueprints and create a Blueprint using the repository and `render.yaml`. Alternatively create a Web Service, select Docker runtime, choose the free instance if offered, and set health check `/api/health` and `PUBLIC_DEMO=1`.
3. Verify the deployment is healthy, visit the generated URL, load the synthetic example, run analysis, review a finding, and export a CSV and JSON.
4. Only after successful verification, put the actual live link in the README and case study. Free instances may sleep and have cold starts. Public demo is local ML only to prevent unauthenticated use of a paid API key. The demo is not hardened for hostile high-volume traffic.

The app binds to `0.0.0.0` in Docker and honors Render's `PORT` variable. Reference: https://render.com/docs/blueprint-spec and https://render.com/docs/web-services.

### Optional local Groq mode

Keep the secret out of source control and screenshots. Use local/private authorized deployments only:

```powershell
$env:GROQ_API_KEY="your-key"
$env:GROQ_MODEL="openai/gpt-oss-20b"
.\.venv312\Scripts\python.exe server.py
```

## Client integration and support plan

Start with a read-only approved transcript source; map reviewed JSON/CSV to a client CRM, ERP or task management system. A production adapter would use an authenticated service identity, least privilege, idempotency, review audit events, retry policies, monitoring and a rollback path. Deploy behind a TLS-enabled authenticated gateway with client-approved retention and residency policies. Test representative meetings and measure extraction precision/recall, reviewer correction rates and workflow time before a pilot. Add tenant isolation, rate limiting, observability, access controls and load testing before real customer use. No live CRM/ERP write, SSO, audio transcription, T5/BART integration, or real client deployment is implemented. The local narrative is deterministic template synthesis, not a trained neural summarizer. Groq narrative is optional and requires explicit consent.

## Provenance

This is a new AI-assisted prototype, distinct from the earlier incomplete academic meeting summarizer. The earlier academic concept inspired the business workflow. Do not claim the prototype was previously delivered to a client or individually written without assistance. Personal contribution should be described based on actual design decisions, code changes, local verification and deployment work performed by the author.
