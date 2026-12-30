# Meeting Action Studio
**A grounded AI meeting-to-action prototype.** An additive new project for the existing [Meeting_Summarizer repository](https://github.com/ARBAZ1233678/Meeting_Summarizer). New work, not a past client implementation or evidence of the applicant's individual work. No real client data or credentials.

## Run locally (Windows)

From this folder:
```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe server.py
```
Open **http://127.0.0.1:8000**. Click **Load synthetic sample**, then **Analyze transcript**. Inspect source references, approve or reject each finding, correct owners/deadlines if needed, approve again, and download approved CSV or JSON.

Linux/macOS: create the venv with `python3 -m venv .venv`, then use `.venv/bin/python` instead of the Windows executable. Python 3.11+; tested Python 3.12. No remote API key required for Local ML, and no external inference call in local mode.

## How the actual AI works

- **Intent classification:** scikit-learn trained pipeline, combining word and character n-gram TF-IDF features with logistic regression. 169 synthetic labelled training examples in five categories. This is genuine CPU-based machine learning, not a fake LLM response or rules alone. Conservative rules guard explicit commitments, plain questions and low-score unknowns.
- **Extractive summary:** TF-IDF cosine centrality, modest intent/length signal and redundancy penalty select exact source turns.
- **Owner and deadline:** explicit pattern extraction only, first-person commitment linked to named speaker or explicit assignment. Otherwise null. Deadline source phrase preserved, not guessed or normalized.
- **Optional Groq LLM:** a genuine server-side HTTP call to Groq's OpenAI-compatible chat completions endpoint. Requires user-provided server key and explicit transcript transmission consent. Validates every quote against the exact source line ID, discards invalid findings, restricts output text to actual transcript (LLM selects and classifies; it cannot insert a paraphrase). No silent fake fallback.
- **Human review:** approve/reject/undo per finding. Owner/deadline edits are marked human-edited and reset approval. Export only approved entries. No automatic sends or task assignment. CSV formula-like leading characters escaped, output DOM uses safe text rendering.

Default local mode: offline after dependencies installed. English text only; no live audio or speech recognition. Small synthetic dataset, not a production-quality model. Ambiguity, multi-turn context, sarcasm and other languages require more data and evaluation. Confidence score is the raw classifier score before safeguards, not calibrated truth probability.

### Optional Groq setup
Use your own authorized key, verify current model availability and terms; service may have rate limits or costs. Do not commit keys or expose them in the browser. If configured, UI allows Groq selection:
```powershell
$env:GROQ_API_KEY="your-own-key"
$env:GROQ_MODEL="openai/gpt-oss-20b"
.\.venv\Scripts\python.exe server.py
```
The model is configurable and not live-verified. Only send data authorized for that provider, check consent. Remote API transport is mocked in tests, not a live request. Local mode is independent.

## Architecture and API

```text
Transcript/TXT → API input validation → stable source IDs
    → local trained ML / optional LLM
    → exact evidence-bound findings + attribution
    → human approve/reject/correct
    → approved-only CSV or JSON → client's approved import adapter
```

`GET /api/health` reports status, local and Groq configuration. `POST /api/analyze` content type application/json:
```json
{"transcript":"Amina: I will send the revised plan by Friday.","mode":"local","consent":false}
```
Return includes schema_version, engine, engine_label, source lines (id/speaker/text), arrays summary/actions/decisions/risks/questions, warnings. Each finding has text, source_id, quote, speaker, owner, deadline, status and optional model_score. Raw API findings are pending; browser review generates approved-only downloads and preserves original evidence plus human_edited and reviewed flags. Full transcript excluded from approved JSON exports; approved quote may still be sensitive. No persistence or transcript logging on prototype server. Browser session is transient; editing transcript clears previous review. Limits 40,000 chars, 300 nonempty lines; API returns 400 invalid input, 403 cross-origin, 413 oversized, 415 media type, 502 provider errors.

CSV headings: task, owner, deadline, source_id, evidence, owner_human_edited, deadline_human_edited, review_status. Use as an explicit approved-data interface; no direct CRM/ERP writes currently.

## Client deployment and support plan
1. Run a read-only pilot on de-identified, authorized transcripts with a labelled gold set created by client staff.
2. Deploy behind an authenticated gateway using organization SSO, TLS, RBAC, tenant isolation, request limits and secret management. Do not expose this development HTTP server directly to untrusted Internet.
3. Map reviewed JSON/CSV fields to existing ERP/CRM/task schema, initially manual imports. Later add client-specific adapter with dry-run, idempotency, approved fields, retries/backoff, audit events and user-confirmed writes.
4. Agree data retention and residency; local ML avoids external AI, but the hosting server still receives transcript. No transcript stored to disk by app. Optional Groq transmits transcript externally after explicit consent. Avoid logging content; no sensitive client data used in demo.
5. Monitor aggregate latency, reliability, precision/recall, human corrections and approved-task throughput; validate with authorized real examples before claiming time savings. Maintain rollback, incident owner and version control.

Container option:
```bash
docker build -t meeting-action-studio .
docker run --rm -p 127.0.0.1:8000:8000 meeting-action-studio
```
Dockerfile provided; container build not verified. This is not a production multi-tenant deployment.

## Reproduce evaluation
```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe server.py --evaluate
```
25 independent hand-written synthetic holdout examples; raw classifier got 24 correct (96%) in offline test, one risk confused with decision. This is strictly a small synthetic intent classification metric, not production accuracy or evidence of business impact. Full matrix and scores in examples/model-evaluation.json. See examples/synthetic-case-study.md.

Optional Chromium smoke-test script:
```powershell
.\.venv\Scripts\python.exe -m pip install playwright
.\.venv\Scripts\python.exe -m playwright install chromium
# server in another terminal: python server.py --port 8765
.\.venv\Scripts\python.exe tests/browser_smoke.py
```
A browser binary was unavailable in the original cloud environment and download was blocked, so real browser execution could not be verified there; unit tests and the actual HTTP endpoint were exercised. Browser script is supplied for local rerun. No live deployment, no live Groq inference test.

## Add to your existing repository
Public main base observed: `104d064ec1d8e7ea405364bba2e3f5f4521f22a8`. Existing historical BART/T5 paths, main.py and hybrid.py were LFS pointers in the verified checkout. Do not delete or replace them. This project is independent.

Extract ZIP in a separate folder, then in Windows PowerShell:
```powershell
# Set these to actual locations
$zip = "$HOME\Downloads\Meeting_Action_Studio.zip"
$dest = "$HOME\Downloads\Meeting_Action_Studio"
Expand-Archive -LiteralPath $zip -DestinationPath $dest
cd "C:\path\to\Meeting_Summarizer"
if (Test-Path .\meeting-action-studio) { throw "Directory already exists; inspect before copying." }
Copy-Item -LiteralPath "$dest\meeting-action-studio" -Destination .\meeting-action-studio -Recurse
git status --short
cd .\meeting-action-studio
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe server.py
```
After testing stop server (Ctrl+C), then:
```powershell
cd ..
git add meeting-action-studio/
git diff --cached --stat
git commit -m "Add grounded meeting-to-action AI workflow prototype"
git push origin HEAD
```
Push only using your authorized account and appropriate branch. No remote push performed: GitHub CLI authentication was absent when checked. Only the new additive folder is in the bundle.
