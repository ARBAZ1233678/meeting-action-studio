# Synthetic case study: GCC multi-branch meeting automation
**New prototype, entirely fictional example. No customer data or measured real client outcome.**

## Problem
A fictional retail operation runs branches in Riyadh and Jeddah. Staff review an ERP integration and discuss approvals, deadlines, operational risks and questions. Without a consistent handoff, commitments may be difficult to find in a long transcript.

## Prototype design
A pasted 12-turn English transcript is processed using a trained TF-IDF and logistic-regression intent classifier plus extractive TF-IDF ranking. Explicit action owners/deadline phrases are extracted, absent details remain null. Every AI-selected record is an exact transcript quotation and source ID. Human review precedes approved JSON or CSV exports.

## Reproducible result
On the included fictional transcript, the local engine identified:
- 3 extractive summary lines
- 5 action candidates, 2 with no explicit owner; no owner is fabricated
- 2 decisions, including read-only pilot and retained manual review
- 2 risks: vendor API access and rate limits
- 1 open question

Example approved candidate L004: "I will send a revised implementation plan by Friday." Speaker/owner Amina; deadline Friday. L006 has no named owner or explicit deadline; both are null. The synthetic 25-example intent-classifier holdout yielded 24/25 before rule overrides. This limited test is not performance on real meetings and users must verify every result. No measured client time savings claimed.

## Integration
Start with a client-approved read-only transcript source and manual reviews. Export approved items from the app and map into CRM/ERP fields; future production adapter should verify the approval event, use idempotency, log only appropriate audit metadata, and never write unreviewed tasks. Deploy behind authenticated gateway with client SSO, TLS, agreed data handling, tenant controls, monitoring, rollback, and secrets management. Remote LLM optional, local inference default. Dockerfile included but not container-build tested.

## Contributions and limitations
This is freshly constructed AI-assisted demonstration code. Explain features only after inspecting the source and running the demo yourself. Do not present it as prior individual work or a client engagement. No audio ingestion, real CRM write, public deployment, or real customer validation. Optional Groq remote transport mocked in tests; actual remote call requires own authorized configuration.
