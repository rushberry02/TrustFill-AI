# Hosting and operation

Verified deployment: **https://trustfill-ai.streamlit.app/** (15 December 2026). Source: `rushberry02/TrustFill-AI`, branch `main`, entry `hosting/entry.py`, Python 3.12. Public prepared-answer review is enabled; live generation is disabled. Model IDs and index name are stored in the platform configuration. Provider keys are not required or installed for this cached deployment. No billing changes were made.

## Recommended free deployment: Streamlit Community Cloud

Use the public GitHub repository after it is published. Deploy the existing Streamlit/FastAPI architecture as one app; no new framework or Docker is required.

1. Sign in at https://share.streamlit.io/ with the GitHub account that can select `rushberry02/TrustFill-AI`.
2. Choose **Create app**, repository `rushberry02/TrustFill-AI`, branch `main`, entry file **`hosting/entry.py`**.
3. In advanced settings select Python **3.12**. The entry-directory `hosting/requirements.txt` selects CPU Torch and includes the frozen root requirements.
4. Start with no provider secrets and `DEMO_LIVE_ENABLED = "false"`. The cached demo works without keys. Keep the app publicly viewable for assessors; Demo Login is the in-app restriction to synthetic data.
5. If controlled live access is required, enter Groq/Pinecone secrets in the platform's server-side Secrets editor using `hosting/secrets.example.toml` as a template. Create the Pinecone index with dimension 384 and cosine similarity before enabling live use. Keep the frozen model IDs and limits unchanged. Do not paste keys into GitHub or chat.
6. Deploy, wait for the app to start, and inspect resource/build logs. Cold starts and the first embedding model download take longer than cached review.
7. In a fresh unauthenticated browser verify the public HTTPS URL, Demo Login, source quotations, editing, explicit approval of the three quick-review answers and approved CSV download. Open a second isolated session and verify approvals are zero. Check the original 60-question draft XLSX/CSV paths and a narrow/mobile viewport.
8. Record the actual URL and verification date in `docs/RELEASE_STATUS.md` and README only after checking the deployed app. Never substitute a guessed subdomain.

Streamlit Community Cloud resource allocation varies; current documentation describes approximately 690 MB minimum and 2.7 GB maximum memory, without a guarantee. Free apps may sleep after inactivity. Local SQLite, session budgets and uploads are temporary; restarts can erase them. Download reviewed work before leaving. A deployment must be tested under actual memory limits before claiming reliable live generation.

Official references: [deployment dependencies](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/app-dependencies), [resource limits](https://docs.streamlit.io/deploy/streamlit-community-cloud/manage-your-app).

## Render alternative

Render's free native Python web service has 512 MB memory and temporary storage. This can be considered for cached demo review with live generation disabled. A measured MiniLM process already used approximately 593 MB before the UI, so this plan is not a reliable full live pipeline host. Do not purchase a larger plan without authorization. See [Render free service limits](https://render.com/docs/free) and [compute plans](https://render.com/docs/compute-plans).

## Local hosting

From the repository root, run `python -m streamlit run streamlit_app.py`. The entry starts its own internal API on port 8000. Set `TRUSTFILL_API_PORT` if that port is occupied. One worker and one instance are supported. `DATA_DIR` controls SQLite and upload storage. `UI_ACCESS_PASSWORD` and `WORKSPACE_TOKEN`, when used, must be strong private server-side values. Private mode exposes upload and batch operations; do not distribute its password to public demo reviewers.

The default demo has no external API consumption. When enabled, one live attempt is allowed per session and two globally per UTC day; an attempt may itself include bounded frozen pipeline retries. Failed attempts count. Local budgets are not durable across ephemeral-host resets. Keys and model access must be checked before enabling; provider errors remain separate from insufficient evidence.
