# TrustFill AI

**Evidence-backed RFP and security questionnaire drafting, with human review.**

Assessment A20, Rishabh iTech Internship Program 2026. Deadline: **17 December 2026, 12:00 PM IST**.

TrustFill AI is a human-supervised enterprise AI prototype. It helps sales engineering, security, compliance and procurement teams answer repetitive Excel/CSV questionnaires from their organization's policy documents. A person checks sources, edits drafts and explicitly approves answers before a final export. It is not a production-certified compliance system.

**Live demo: [trustfill-ai.streamlit.app](https://trustfill-ai.streamlit.app/)** — verified on 15 December 2026, including fresh InPrivate access, Demo Login, editing, explicit approval, citations, and XLSX/CSV downloads. Live provider generation is disabled; prepared review works without API keys. See [release status](docs/RELEASE_STATUS.md).

## Try it

Start the app locally, then click **Demo Login**. No credentials are required. Twelve fictional MeridianCloud policies and sample questionnaires are preloaded in your isolated session.

1. Review a prepared answer, source quotations and confidence signals.
2. Edit or explicitly approve each of the three quick-review answers.
3. Open Export and download the approved selection, or download a clearly labelled draft.
4. Select the original 60-question workbook to inspect seven curated examples and the visibly unfinished questions.

Prepared drafts are labelled **previously generated**. They were checked against source quotations by the implementation assistant and require your approval. They are not independent human validation or representative accuracy evidence. Controlled live generation is disabled by default; when configured it allows one selected question per session and two attempts per UTC day across the server. Cached review continues without Groq. Download your work before leaving: sessions expire after two hours and free hosting storage is temporary.

![Actual hosted Demo Login screen](docs/screenshots/demo-login.png)

[Mobile landing view](docs/screenshots/demo-login-mobile.png) ? [Desktop and mobile verification](docs/landing_verification.json)

## Problem and solution

Security questionnaires repeat questions across customers, but researching policy scope, exceptions and commitments takes time. Copying an old answer can silently introduce unsupported claims. TrustFill retrieves relevant policy sections, generates a structured draft, exposes quotations and missing information, and routes uncertain answers for review. The reviewer retains responsibility for commitments, certifications and final responses.

Private authenticated workspaces support document upload, Excel/CSV upload, sequential question processing, answer editing, approval and original-template exports. Public demo sessions use a restricted synthetic workspace and cannot access private assessment records, administrative functions or arbitrary public API generation.

## Workflow and architecture

**Knowledge Base → Questionnaire → Generate → Review → Export**

```mermaid
flowchart LR
  KB[MD / TXT / text PDF] --> CH[Section chunks]
  CH --> BM[BM25]
  CH --> PC[MiniLM embeddings / Pinecone]
  Q[XLSX / CSV question] --> R[Hybrid RRF retrieval]
  BM --> R
  PC --> R
  R --> G[Groq draft + verification]
  G --> V[Citations / confidence / review route]
  V --> DB[SQLite results + audit]
  DB --> H[Human edit and approval]
  H --> EX[Template-preserving export]
```

Streamlit serves the interface. A cohosted FastAPI gateway provides session boundaries and mounts the private API. LangGraph coordinates the frozen answering workflow. Each completed result is saved independently. Provider failures are processing errors, separate from evidence abstentions. Regeneration clears prior decisions and retains the earlier state in the audit history. See [architecture](docs/ARCHITECTURE.md).

## Technology choices

| Component | Purpose |
|---|---|
| Python 3.12, FastAPI, Pydantic | Typed request and structured-answer validation |
| Streamlit | Simple review interface without a separate frontend framework |
| LangGraph | Explicit retrieve/generate/validate/confidence/route/save workflow |
| all-MiniLM-L6-v2 / Sentence Transformers | 384-dimensional local document/query embeddings |
| Pinecone 7.3, BM25, reciprocal-rank fusion | Complementary semantic and lexical retrieval |
| Groq | `openai/gpt-oss-120b` generation; `qwen/qwen3.8-27b` verification |
| SQLite / file locks | Single-instance persistence, audit and sequential processing |
| OpenPyXL / CSV, PyMuPDF | Questionnaire preservation and text-PDF extraction |
| Pytest | Offline regression tests with mocked provider behavior |

No OCR, production SSO or multi-instance database is claimed. Scanned PDFs require text extraction outside this prototype.

## Repository structure

```text
app/                       frozen answering pipeline and private API
frontend/app.py            Streamlit interface and entry gate
hosting/                   demo sessions, gateway, cached assets, cloud entry
dataset/knowledge_base/    twelve original fictional policies
dataset/questionnaires/    original 60-question XLSX and CSV
evals/evaluate.py           metric functions; private benchmark inputs excluded
tests/                     50 offline tests
docs/                      methodology, acceptance, architecture, learning guides
scripts/create_index.py    explicit Pinecone index setup
requirements*.txt          preserved application dependencies
streamlit_app.py           local cohosted app entry
```

## Installation and startup

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
Copy-Item .env.example .env
.venv\Scripts\python -m streamlit run streamlit_app.py
```

Open the URL printed by Streamlit. Demo Login works without provider keys. Do not run the old private API launcher alongside this entry on the same internal port. Linux/free hosting uses `hosting/entry.py` and `hosting/requirements.txt`, selecting CPU Torch to avoid GPU wheel overhead.

To enable private live work, configure keys in `.env`, create a compatible Pinecone index using `python -m scripts.create_index`, and set a strong private workspace password/token. Never commit `.env`. Initial embedding use downloads model weights and requires network access and sufficient memory. The Windows lock file records the original tested environment; the hosting dependency overlay selects CPU Torch on Linux without changing the frozen root dependency files.

| Variable | Meaning |
|---|---|
| `GROQ_API_KEY`, `PINECONE_API_KEY` | Server-side provider credentials; not needed for cached demo |
| `GROQ_MODEL`, `GROQ_VERIFY_MODEL` | Frozen generation/verification model IDs shown above |
| `GROQ_TPM_BUDGET` | Frozen pacing budget: 7500 |
| `GROQ_MAX_COMPLETION_TOKENS`, `GROQ_REASONING_EFFORT` | Frozen values: 4000 and `low` |
| `PINECONE_INDEX` | Existing 384-dimensional cosine index, default `trustfill-ai` |
| `WORKSPACE_TOKEN` | Private API bearer secret; official entry generates one if absent |
| `UI_ACCESS_PASSWORD` | Optional private sign-in password, at least 24 characters |
| `DEMO_LIVE_ENABLED` | Default false; enables tightly limited synthetic live attempts |
| `DATA_DIR` | Local SQLite and uploaded-file storage, default `runtime` |
| `TRUSTFILL_API_PORT` | Internal backend port, default 8000 |
| `HIGH_CONFIDENCE`, `MEDIUM_CONFIDENCE` | Frozen routing thresholds: 85 and 60 |

The entry sets its internal API URL and requires the sign-in gate. Browser clients use the app URL; server-to-server loopback does not require a public localhost endpoint. Keep model IDs, prompts and retrieval settings frozen for assessment comparisons. Hosting secrets example: [hosting/secrets.example.toml](hosting/secrets.example.toml).

## Dataset and evaluation

MeridianCloud v1.1 was supplied with the assessment. It is synthetic; the policies describe a fictional company. Original policy and questionnaire bytes are preserved. The XLSX and CSV contain the same 60 questions, including ten intentionally unanswerable questions. Private ground truth, split membership and checkpoints are excluded from publication. A derived three-question CSV and seven curated saved draft examples support the demo; they are not a new benchmark.

Retrieval results are expected-section recall@10. **Retrieval recall is not answer accuracy.**

| Split | Questions with expected sections | BM25 | Dense | Hybrid |
|---|---:|---:|---:|---:|
| Development | 39 | 63.82% | 77.84% | 80.75% |
| Held-out | 20 | 78.75% | 79.58% | 84.17% |
| Overall | 59 | 68.88% | 78.43% | 81.91% |

The evaluation run is concluded. Partial answer review covers **50/60 drafts**: 37/40 development and 13/20 held-out. Coverage is 83.33%. Citation provenance validity is 96.36%, citation semantic support 93.64%, required-fact coverage 68.35%, and strict full-rubric correctness **20/50 = 40.00%**. The correct-reviewed fraction across all 60 questions is **33.33%**. Unsupported claims are **8/156 = 5.13%**; zero fabricated certifications were found among reviewed outputs. Mean latest per-question processing time was 162.20 seconds, including pacing, retries and host waits.

These are **Codex-assisted implementation-assistant evaluations, not independent human validation**. Annotations are bound to generated-answer hashes. Abstention results are six correct abstentions and one false abstention: precision 85.71%, recall across all ten expected unanswerable questions 60%. All ten checks have not passed. All sixty questions were attempted; ten remain Qwen verification errors involving the unresolved 1,000 versus 8,000 TPM discrepancy. No models or billing were changed to bypass it. No further provider calls are scheduled. See [methodology and limitations](docs/PUBLIC_EVALUATION.md), [provider diagnostics](docs/PROVIDER_LIMITS.md), and separate safe [development](docs/evaluation_development.json), [held-out](docs/evaluation_held_out.json) and [overall](docs/evaluation_overall.json) reports. Retrieval recall is not answer accuracy.

## Testing and safeguards

```powershell
python -m compileall -q app frontend hosting tests streamlit_app.py
python -m pytest -q
python -m pip check
```

The current local suite has **50 passing tests**, including demo login, session isolation, explicit approval, export gates, regeneration invalidation, audit preservation and provider outages. Providers are mocked in automated tests; those tests do not establish live answer accuracy. The public tests use synthetic fixtures and supplied public documents, without private answer keys. Full benchmark reproduction requires separately authorized private evaluation inputs.

Original-template validation preserved 295/295 unrelated XLSX cells and 240/240 unrelated CSV values. Actual hosted browser checks passed: three explicitly approved quick-review CSV rows, full 60-question XLSX/CSV drafts, source quotations, edited-answer audit and clean InPrivate session isolation. Browser-downloaded files preserved 295 unrelated XLSX cells and 240 unrelated CSV values, including workbook styles and structure. Deployment verification is reported in [release status](docs/RELEASE_STATUS.md), with unverified items labelled.

Secrets stay server-side. Owner checks isolate demo sessions; no assessment answers are preapproved. Drafts and final approved exports are distinct. Spreadsheet-formula defenses, file size limits, citation checks, source version warnings and audit history reduce accidental misuse. They do not provide production security certification. The frozen pipeline fingerprint is `51aa800d688230212f9b0a34ad165193851a8c5a7a414da981a8b42acd253da2`.

## Limitations and future work

Missing qualifiers, unsupported inferences, invalid quotations and false abstentions occurred in reviewed outputs. Confidence is an uncalibrated heuristic. Free provider quotas can interrupt generation. First embedding startup consumes memory and may download weights; free hosting can sleep or reset temporary storage and local quotas. The prototype supports a single worker/instance. It does not implement approved-answer reuse, OCR, production SSO or durable distributed tenancy. See the [requirement acceptance checklist](docs/SUBMISSION.md).

Future work should begin with independent human evaluation, stronger quotation/claim alignment, calibration and durable tenant storage. Approved-answer reuse with freshness checks is a future feature, not a completed bonus. Any improvement after held-out review needs a new evaluation set and a separately versioned configuration.

## Proposed business model

Target customers are smaller B2B SaaS security and sales teams. A possible future subscription could combine a workspace fee with bounded questionnaire usage and human-review services. No commercial prices, subscriptions or payments are implemented. Pricing requires customer research, provider cost measurement and production security work; this assessment uses free-tier resources only.

## Development disclosure and learning

OpenAI Codex assisted implementation, debugging, tests, documentation and fact-level rubric review. Groq models generated and verified draft answers. Implementation-assistant evaluation has a conflict of independence and is labelled accordingly. No independent human accuracy sign-off is claimed.

Read [architecture](docs/ARCHITECTURE.md), [Learn the project](docs/LEARN_THE_PROJECT.md), [interview preparation](docs/INTERVIEW_PREPARATION.md), [acceptance checklist](docs/SUBMISSION.md) and [hosting instructions](docs/HOSTING.md). The longer learning guides describe the underlying private pipeline; use this README and `hosting/` for the final demo entry.
