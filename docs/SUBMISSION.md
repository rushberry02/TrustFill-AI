# Submission status and acceptance

TrustFill AI is a human-supervised enterprise AI prototype for assessment A20. The assessment deadline is 17 December 2026, 12:00 PM IST. This document separates implementation from external verification.

## Mandatory requirements

| Requirement | Status | Evidence and scope |
|---|---|---|
| Excel/CSV questionnaire upload | Implemented and tested | Private workspace parser and upload API; both original 60-question templates parsed. |
| Knowledge-base document upload | Implemented and tested | Private authenticated MD/TXT/text-PDF ingestion. Public demo uses preloaded synthetic documents. |
| Evidence retrieval per question | Implemented and tested | BM25, Pinecone dense search and reciprocal-rank fusion; measured retrieval recall below. |
| Draft answer generation | Implemented but partially verified | 48/60 saved assessment drafts; provider failures and pending questions remain. |
| Source citations | Implemented and tested | Source IDs, section IDs and quotations visible; citation validity is imperfect in measured outputs. |
| Confidence scores | Implemented and tested | Heuristic scores and routing signals; these are not calibrated probabilities. |
| Low-confidence review queue | Implemented and tested | Confidence routing, private review filtering and public low-confidence/incomplete filter. |
| Human editing and approval | Implemented and tested | Explicit decisions; original model answer retained; regeneration clears decisions. |
| Original-format export | Implemented and tested | XLSX/CSV exports, final approval gate and labelled drafts. 295/295 unrelated XLSX cells and 240/240 unrelated CSV values preserved in the original template checks. |
| Sixty-question sample | Implemented and tested | Original XLSX and CSV represent the same 60 questions, not 120 independent questions. |
| Ten intentionally unanswerable questions | Implemented but partially verified | All ten are in the supplied dataset. Six correct abstentions and one false abstention observed; recall across ten is 60%. All ten checks have not passed. |
| Prevent invented certifications/unsupported claims | Implemented but partially verified | Evidence-constrained prompts, structured checks and human approval. Zero fabricated certifications among 48 reviewed drafts; unsupported claims still occurred. |

## Bonus requirements

| Requirement | Status | Scope |
|---|---|---|
| Previously approved answer reuse | Not implemented | No automatic approved-answer cache is claimed. Saved demo examples are demonstration assets, not approved-answer reuse. |
| Stale-answer warnings after document change | Implemented and tested | Knowledge-base version tracking and stale flags; see private workflow tests. |
| Per-question audit trail | Implemented and tested | Generation, editing, approval and regeneration history; demo sessions cannot read other sessions' records. |

## Demo and deployment scope

Demo Login requires no credentials. Each reviewer receives a separate two-hour synthetic workspace with twelve policies, the original 60-question workbook and a derived three-question quick-review CSV. Seven curated, previously generated examples are available in the full workbook; three appear in the quick review. No answer starts approved. Prepared examples were checked against source quotations by the implementation assistant; they are not an independent human evaluation or a representative accuracy sample.

Live demo access is disabled by default. When explicitly enabled and configured, it permits one selected question per session and two attempts per UTC day across the single server process. Failed attempts count. Only prepared question IDs are eligible. Quota errors pause public generation. Saved examples remain usable. Restarting an ephemeral host can reset the local budget; do not enable public live generation without accepting that limitation. This is not an abuse-resistant production quota system.

Public GitHub and hosted deployment verification are recorded in `docs/RELEASE_STATUS.md`. A prepared deployment is not a verified deployment.

## Preservation

The frozen answering pipeline fingerprint is `51aa800d688230212f9b0a34ad165193851a8c5a7a414da981a8b42acd253da2`. New `hosting/` modules and the frontend entry gate add authentication, synthetic session boundaries and deployment wiring. They do not modify `app/`, answering prompts, model IDs, retrieval settings or the original corpus. Private checkpoints and answer keys are excluded from the public release and preserved locally.

## Local acceptance evidence

The finalization test suite currently has 50 passing tests, including eight demo boundary regressions (mocked providers). Python compilation and installed dependency consistency checks pass. An unused optional package was removed from the local environment; frozen dependency files were unchanged. Fresh-checkout test setup creates the temporary directory parent without requiring private runtime files. Live provider accuracy is evaluated separately. See `docs/RELEASE_STATUS.md` for later results.
