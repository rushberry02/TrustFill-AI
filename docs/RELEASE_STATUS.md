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
- Actual download hashes and verification scope: `docs/hosted_verification.json`. Mobile viewport and full live generation on the host remain unverified.
- Provider validation: partial at 48/60 (36 development, 12 held-out), all 48 hash-bound implementation-assistant reviews; existing checkpoints preserved. The bounded continuation stopped on EMP-02 HTTP429, requested1087 tokens versus reported1000TPM while headers showed8000. No original known TPM failures were replayed. Remaining: nine TPM errors, one transient error, one daily-quota error and one pending question. No further provider calls are scheduled.

Deployment instructions are in `docs/HOSTING.md`. Later verification results replace pending entries only when observed.
