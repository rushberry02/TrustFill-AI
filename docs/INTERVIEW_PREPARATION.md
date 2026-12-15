# Interview preparation

## 60-second introduction

“I built TrustFill AI for assessment A20. It imports an Excel or CSV security questionnaire and drafts responses using company policies. It combines Pinecone semantic retrieval with BM25 keyword search using Reciprocal Rank Fusion. Groq produces structured answers; deterministic citation checks and a separate semantic verification call check the draft. A transparent confidence heuristic helps prioritize review. Every final answer requires a person to approve it. SQLite saves each question so failed requests do not erase earlier work. Export uses the original workbook to retain formatting. The sample company is fictional, and I report actual tests and retrieval measurements separately from answer accuracy.”

## Three-minute explanation

Start with the problem: answering questionnaires repeatedly requires finding reliable policy evidence and preserving qualifications. Show the four-step UI and one saved question. Explain ingestion: file checks, text extraction, numbered sections, stable hashes and 384-dimensional MiniLM vectors. Explain retrieval: Pinecone cosine and BM25 ranks combine using RRF, with shared chunk IDs preserving provenance.

Then describe the six-node LangGraph workflow. The generator only sees retrieved evidence. A citation must identify a supplied chunk and contain a real quotation. A second call checks the draft's assertions and requested parts; it can still be wrong. One regeneration is allowed, then issues force review. Explain the weighted confidence signals and caps. Do not call confidence probability.

Finish with persistent review and export. An edit preserves the AI draft, a separate action approves it, unresolved exports are labelled drafts, and the original workbook is the export template. Report current test/evaluation numbers from progress.md at interview time. State current limits honestly: private single-owner deployment, free-provider quotas, synthetic small dataset, no OCR or public tenant authentication. Explain the next improvement you would validate rather than claiming production readiness.

## Forty project-specific questions

1. **Why Pinecone instead of local cosine search?** Pinecone is required by the assessment and stores/query vectors remotely with namespaces. For only 191 chunks local cosine would be simpler; I accepted network dependence to meet the required architecture.

2. **Why BM25 when embeddings exist?** Security terms and identifiers often need literal matching. Semantic vectors handle paraphrases. Neither wins every question; I measure all three methods rather than assuming hybrid is better.

3. **How does RRF work here?** Each occurrence at rank r contributes 1/(60+r). I sum by chunk ID and sort. A chunk found well in both lists can rise above one found in only one. Raw cosine and BM25 scores are not added.

4. **Why LangGraph instead of a chatbot?** This is a controlled document workflow, not open-ended chat. Six named steps make validation and one retry explicit. A plain function sequence would also work; LangGraph is part of the required stack.

5. **Why FastAPI rather than Flask?** FastAPI integrates typed Pydantic inputs, multipart uploads and Swagger. Flask could implement the same API but needs more manual request/schema handling.

6. **How do citations get validated?** The ID must be in the retrieved set, belong to the current KB, match document/section and quote source text after whitespace/case normalization. Fact references must also have citations. This proves provenance, not entailment.

7. **How do you prevent hallucinations?** Restrict generation to evidence, require structured citations/facts, reject invalid references and unsupported numerical claims, run semantic verification, retry once and require human review. These controls reduce risk; none guarantees zero hallucinations.

8. **How is confidence calculated?** Coverage 25%, cosine relevance 15%, citation validity 25%, semantic claim support 25%, completeness 10%. Invalid/unsupported or non-supported answers cap at 59; incomplete answers cap at 84. All final answers require approval.

9. **How do No and insufficient evidence differ?** No requires a documented negative. Missing information cannot justify No. The prompt and review UI preserve that distinction; the answerability schema does not force binary answers.

10. **How are rate limits handled?** Sequential question processing, conservative in-process token pacing, bounded retries and Retry-After delays. A failure stays an error with saved prior results. Free quotas can still require a later resume.

11. **How is Excel formatting preserved?** Open the original workbook, update only the mapped answer/evidence/comment cells, save new bytes. Tests compare instructions, unrelated values, styles, dimensions, validations, freeze panes and filters on the actual supplied workbook.

12. **How is evaluation leakage prevented?** Runtime only loads the knowledge_base allowlist. Evaluation code is a separate package and not copied into the Docker runtime. Questionnaire rows provide questions only, never expected answers. Tests check runtime source imports; the architecture is a boundary, not a malicious-local-code sandbox.

13. **How are knowledge bases isolated?** API records require the authenticated owner, and namespace is derived from the owned KB ID. Retrieved remote IDs must also exist in the current local chunk set. A namespace name alone is not authentication.

14. **How would this scale to thousands of questions?** SQLite JSON scanning, rebuilding BM25 and sequential calls become bottlenecks. Measure them first, then use indexed relational tables, a cached BM25 corpus and bounded workers with durable jobs. Current process-local token pacing is simplest with one API worker.

15. **Why section-aware chunks?** Policies already have meaningful numbered sections. Chunking there retains qualifications and precise citation references. Long sections overlap in smaller windows; semantic chunking is unnecessary before evidence shows a benefit.

16. **How are IDs stable?** SHA-256 hashes namespace, filename, page, heading, offset and text. Re-ingesting unchanged content produces the same IDs. Changed text gets new IDs and old remote hits are filtered from current retrieval.

17. **What happens if the embedding model fails to load?** Indexing or retrieval fails with a processing error; I do not pretend vectors exist or silently switch databases. The model loads lazily, so health and parsing can still work.

18. **What happens if Groq returns invalid JSON?** Pydantic parsing fails and a bounded retry occurs. Exhausted retries produce an error, never a fabricated fallback answer.

19. **Why use a second model call?** Exact quote checks cannot determine whether an assertion follows from a passage. A focused verification call checks claims and completeness. It uses Qwen while GPT-OSS 120B drafts; both use Groq and can still share mistakes, so it is a signal rather than ground truth.

20. **Can the model invent a chunk ID?** It can emit one, but validation rejects it because IDs must exist in the actual evidence provided to generation. After one unsuccessful regeneration, confidence is capped and review is required.

21. **How do you verify certification claims?** There is no certification answer lookup by question ID. Generation must cite source statements; deterministic provenance and semantic checks apply, and reviewers inspect exact status/qualifiers. Missing certifications are insufficient evidence. No live zero-fabrication result is claimed without evaluation.

22. **Why not use the LLM's confidence?** Self-reported confidence can sound certain without evidence. The application computes weighted signals, applies hard caps and shows their origin. Some signals still depend on the verifier, which is an explicit limitation.

23. **What is the difference between processing and review state?** Pending/processing/error describe computation. Answerability describes support. Review status records the person's decision. The combined display status is convenient, but those stored fields remain separate.

24. **What happens when a human edits?** human_answer is stored separately and human_edited is marked. The AI result remains intact. Editing returns the item to review and does not automatically verify or approve the new content.

25. **Can a draft be exported?** Yes, explicitly labelled DRAFT with unresolved status comments and a draft filename. Fully approved export refuses any unapproved question.

26. **How do you stop spreadsheet formula injection?** Prefix output beginning with formula operators (after leading whitespace) with an apostrophe before writing. Original unrelated formulas remain untouched. Tests use a malicious formula-like human answer.

27. **What if the app restarts halfway?** Each completed question is saved. Records left processing can be resumed. This is restart recovery through explicit resume, not a durable distributed task engine.

28. **Why SQLite JSON bodies?** They keep persistence code small enough to study. Ownership queries are parameterized. The trade-off is limited reporting/indexing and whole-record reads; normalized tables would suit a larger application.

29. **What does cosine similarity mean?** It compares vector direction, approximately how semantically related texts are under the embedding model. A score is not an answerability probability or proof that a passage answers every part.

30. **Why is the embedding dimension 384?** all-MiniLM-L6-v2 produces 384 values per text. Pinecone's index dimension must match exactly; validate_index checks this before data operations.

31. **What if Instructions is the active worksheet?** The parser scans each worksheet for required header aliases and stores the identified sheet name. It rejects ambiguity instead of silently choosing the first sheet.

32. **How do you handle PDFs?** PyMuPDF extracts per-page text with page metadata. Encrypted, oversized, too-long and image-only PDFs are rejected. OCR is outside this prototype.

33. **What security model does the public demo have?** Current application is a private single-owner prototype. Public mode is read-only and refuses uploads/mutations. A safely interactive sample-only public demo still needs seeding and session isolation before publication.

34. **What do the 21 tests establish?** Deterministic parsing, data boundaries, workflow retry behavior, approval/export rules and known failure paths. Mocked provider tests do not establish live generation accuracy or universal prompt injection resistance.

35. **What does the first BM25 result show?** Development macro expected-section recall@10 was 0.5982. It measures retrieved expected source sections, not correct final answers. Compare actual dense/hybrid results separately with disclosed k values.

36. **How do you evaluate required facts?** An independent semantic reviewer checks every expected fact and prohibited claim using the rubric. Keyword matches are not sufficient. The evaluator accepts human annotations and leaves semantic metrics null when absent.

37. **How do you keep held-out results honest?** Use development only for iteration, freeze source/configuration before held-out processing and do not retune on held-out expected answers. The corpus is synthetic with one author, so even that split has limited independence.

38. **Which bugs actually occurred?** New native extensions were blocked by Windows Application Control; compatible pins fixed imports. A workbook test initially compared dimension object identity; it now compares saved attributes. First smoke requests had provider failures after one success; bounded rate handling and pacing were added and require actual rerun evidence.

39. **Which bonus features exist?** Generated results and human actions are audited with timestamps/model/evidence. Replaced source documents mark affected answers stale, revoke approval and require regeneration. This checks retrieved filenames conservatively; newly added documents can have wider semantic effects that it does not detect. Approved answer reuse remains deferred.

40. **What would you improve next?** Finish live development/held-out evaluation with independent semantic annotations, inspect retrieval misses, improve source-change handling, add safely isolated sample demo sessions, and verify an actual deployment URL. Prioritize measured reliability over extra agents or UI decoration.

Additional practical points to explain: long hash copying was replaced by exact E1/E2 request labels; output truncation is an error rather than an abstention; per-minute limits differ from daily limits; every verifier issue forces review even if its summary boolean says true. Original Excel dropdown constraints required a separate categorical response plus explanation in Comments. Invalid source quotations are omitted from exports. The SDK transport timeout fix uses a bounded official REST metadata check and the official SDK for vector operations.

## Decisions and observed challenges

Compatible dependency pins were necessary for this Windows machine; installed-latest is not equivalent to working. SDK pinning uses the familiar Pinecone dense-vector API while preserving an upgrade path. One model advertised in older documentation was unavailable in the actual account; the model catalog was queried before choosing gpt-oss-20b. The first successful draft received high heuristic confidence but did not include every extra fact in the evaluation expected answer; completeness must be assessed with an explicit rubric. State this distinction rather than asserting that a high score proves correctness.

Check docs/progress.md and current raw evaluation JSON immediately before the interview. Replace pending statements only with real new evidence. Do not memorize unfinished deployment or evaluation as completed work.
