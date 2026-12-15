# Architecture

```mermaid
flowchart TD
  U[Reviewer browser / HTTPS] --> S[Streamlit entry]
  S --> A[FastAPI gateway / internal loopback]
  A --> D[Isolated synthetic demo session]
  A --> P[Authenticated private workspace]
  D --> C[Prepared examples / no provider required]
  D --> L[Bounded single-question live request]
  P --> F[Frozen answering pipeline]
  L --> F
  F --> R[BM25 + MiniLM / Pinecone + RRF]
  R --> G[Groq generation + verification]
  G --> V[Citation checks / confidence / review routing]
  V --> Q[SQLite question results and audit]
  C --> Q
  Q --> H[Human edit / explicit approval]
  H --> X[Template-preserving XLSX / CSV export]
```

The official hosting entry runs one Streamlit process and one internal Uvicorn worker. Browser requests use the platform HTTPS endpoint; loopback calls connect the two cohosted server processes and are not browser-facing URLs. No separate public backend service is needed.

`app/` contains the frozen answering pipeline. LangGraph runs retrieval, generation, validation, confidence, routing and saving. A failed provider request is a processing error; a completed answer with insufficient evidence is an abstention. A failure never establishes that a policy is absent. Each result is saved separately.

`hosting/` handles anonymous demo sessions, budgets and entry wiring. Session bearer tokens stay in Streamlit server state. Only hashes are stored in SQLite; ownership checks protect every demo project and answer operation. Private authentication uses a separate server-side secret. The demo has no arbitrary uploads, unrestricted batch generation or administrative views. It cannot access the private assessment owner.

SQLite and uploaded files are local to a single instance. Multiple independent replicas, shared production quotas, durable cross-host storage, SSO and enterprise tenancy are outside this prototype's scope. Temporary hosting disks lose reviewer work on restart; download before leaving.

Cached demo review loads neither embedding weights nor provider clients. Live generation loads Sentence Transformers, downloads the MiniLM model if uncached, embeds the synthetic corpus and uses a separate Pinecone namespace. First live use is slower and needs considerably more memory. Existing measurements reached approximately 593 MB before Streamlit overhead, making a 512 MB host unsuitable for a reliable full live demonstration.
