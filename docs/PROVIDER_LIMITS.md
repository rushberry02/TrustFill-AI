# Provider validation closed with an unresolved limit discrepancy

The current run is concluded at **50/60 saved drafts**. All sixty questions have been attempted; ten remain processing errors. No further provider calls or automatic retries are scheduled. Models, billing, prompts, retrieval settings and verification rules were not changed.

The last bounded continuation checked quota before processing. On 15 December 2026 at 12:03 UTC, generation headers reported 12 requests remaining and verification headers reported 36; both reported an 8,000-TPM token limit. Two additional drafts completed. The former daily-quota item, TPR-02, reached verification but failed there.

The final Qwen verification failure for TPR-02 was observed at **12:09:14 UTC (17:39:14 IST)**:

| Diagnostic | Observed value |
|---|---|
| Model | `qwen/qwen3.8-27b` |
| Phase | Verification |
| HTTP status | 429 |
| Error scope | Per-minute token limit |
| Requested tokens in error | 1,206 |
| Limit in error | 1,000 TPM |
| Token limit in response headers | 8,000 TPM |
| Remaining tokens in response headers | 8,000 |
| Remaining requests in response headers | 33 |
| Token-reset header | 1 ms |

The user previously inspected the project dashboard and reported 8,000 TPM. The actual rejection remains inconsistent with both that dashboard value and the response headers. Its cause has not been established. A successful tiny quota probe does not establish that a larger verification payload will be accepted.

The nine already known Qwen failures were not replayed during this continuation. The TPR-02 failure brings the unresolved total to ten Qwen-limit errors. Private diagnostic records preserve earlier failures and the final response headers without publishing provider identifiers, credentials, payloads or raw logs.

These errors are **not evidence abstentions** and are not credited as correct answers. Abstention results remain six correct and one false abstention: precision 85.71%, recall across all ten intentionally unanswerable questions 60%. All ten checks have not passed.

The public hosted application remains a prepared-answer demonstration with live generation disabled. Saved review, explicit approval and exports do not require provider availability. Any future live evaluation needs a separately authorized run after effective provider capacity is established; it is outside this concluded run.
