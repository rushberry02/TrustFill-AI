# Release verification status

Last local verification: 15 December 2026 (IST).

- Automated tests: 50 passed; one upstream LangGraph pending-deprecation warning.
- Python compilation: passed for application, frontend, hosting and tests.
- Installed dependency consistency: passed (106 packages); frozen dependency files unchanged.
- Frozen answering pipeline: fingerprint checked by regression test; unchanged.
- One-click Demo Login: observed in a real local browser.
- Public repository: https://github.com/rushberry02/TrustFill-AI — published and opened without authentication; clean allowlist and complete Git history scanned for secrets.
- Public hosted app: https://trustfill-ai.streamlit.app/ — deployed on Streamlit Community Cloud, Python 3.12, `hosting/entry.py`; verified in a fresh Edge InPrivate window without account sign-in.
- Hosted Demo Login, citation/confidence inspection, answer editing, explicit approvals, audit history and downloads: passed. Three-question approved CSV and full 60-question draft XLSX/CSV downloaded through the browser and checked locally.
- Hosted export preservation: 295/295 unrelated XLSX cells, 240/240 unrelated CSV values, worksheet structure, styles, validation, freeze panes and filters preserved.
- Hosted session isolation: a second InPrivate reviewer had zero approvals and the original unedited draft.
- Hosted provider behavior: generation button disabled with a clear message; prepared examples remain available. Provider keys are not installed in this cached deployment.
- Billing: unchanged. Cloud build completed in approximately two minutes for this observed first deployment; future cold starts can vary.
- Actual download hashes and verification scope: `docs/hosted_verification.json`. The updated landing page was verified at 1440x1000 (desktop), 390x844 (mobile) and 320x740 (narrow mobile) with no horizontal overflow. Full live generation remains unverified.
- Provider validation: CONCLUDED at50/60saved drafts (37development,13held-out); all50reviews bound to actual answer hashes. All60questions attempted,10Qwen verification errors remain,0pending. TPR-02 rejected1206tokens against1000TPM despite8000TPM headers; earlier nine failures were not replayed. No further provider calls or automatic retries are scheduled. See `docs/PROVIDER_LIMITS.md` and separate safe split reports.

Deployment instructions are in `docs/HOSTING.md`. Later verification results replace pending entries only when observed.

## Landing presentation refresh

The hosted landing page now uses a shield/checkmark wordmark, enterprise subtitle, concise hero, primary Demo Login, three feature cards, a five-step workflow and verified statistics: 60 sample questions, 12 policy documents and 50 passing tests. Prepared-answer and live-disabled disclosures remain explicit. Private sign-in is hidden when its existing password guard disables it. No backend, model, prompt, retrieval, verification or reviewer-function changes were made. All 50 regression tests pass. Actual hosted Demo Login, citation/confidence display and edit/approval/audit controls were checked after publication. See `docs/landing_verification.json` and the current desktop/mobile screenshots.
