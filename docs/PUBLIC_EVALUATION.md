# Evaluation methodology and limitations

The supplied MeridianCloud dataset contains twelve fictional policy documents, two representations of a 60-question questionnaire, ten intentionally unanswerable items, and private assessment material. Public source includes policies and questionnaire templates. Ground-truth keys, split membership, raw rubric annotations, private checkpoints and individual evaluation outputs are withheld.

Development and held-out reports remain separate. Configuration was frozen before held-out answer review. The pipeline was not tuned after examining held-out answers. Retrieval metrics are macro expected-section recall, not answer accuracy. Of 60 questions, 59 have expected contextual source sections; nine of those are intentionally unanswerable. A retrieved contextual passage does not necessarily contain an answer.

| Split | Scored questions | BM25@10 | Dense@10 | Hybrid@10 |
|---|---:|---:|---:|---:|
| Development | 39 | 63.82% | 77.84% | 80.75% |
| Held-out | 20 | 78.75% | 79.58% | 84.17% |
| Overall | 59 | 68.88% | 78.43% | 81.91% |

The development ranking report predates later confidence/export/operational changes. Its retrieval recipe and k values are unchanged; the private provenance report preserves both fingerprints. Held-out ranking results match the frozen fingerprint.

## Partial answer quality

48/60 completed drafts: 36/40 development, 12/20 held-out. Eleven saved provider errors and one unattempted question remain. Processing coverage is 80.00%.

| Measure | Observed result |
|---|---:|
| Citation provenance validity | 96.26% |
| Citation semantic support | 94.39% |
| Required-fact coverage | 66.89% |
| Strict full-rubric correctness | 19/48 = 39.58% |
| Correct-reviewed fraction across all questions | 19/60 = 31.67% |
| Unsupported-claim rate | 7/148 = 4.73% |
| Fabricated certifications | Zero among reviewed outputs |
| Mean latest per-question processing time | 164.34 seconds |

Latency includes pacing, retries and host waits. It is not isolated model inference time. Counts are partial; missing outputs are not scored as successful answers.

Fact-level reviews are **Codex-assisted implementation-assistant evaluations, not independent human validation**. Reviews identify required facts, qualifiers, claim support and citation semantics. Each annotation is tied to the actual generated-answer SHA-256; stale annotations are not credited. The public metrics are aggregate summaries of private assessment runs. Unit tests use synthetic fixtures and do not depend on excluded answer keys. Reproducing the full benchmark requires authorized private ground truth, split files, saved outputs, annotations and provider access; the public repository alone cannot reproduce those private benchmark results.

## Abstentions and known failures

Six correct abstentions, one false abstention: precision 85.71%, recall across all ten expected unanswerable questions 60%. All ten checks have not passed. Remaining capacity-blocked items are not evidence abstentions.

Reviewed weaknesses include missing scope/time qualifiers, inferred support beyond the cited passage, a false abstention despite available evidence, invalid ellipsized quotations and hyphen normalization mismatches. Numeric validation can misinterpret evidence-label digits. Confidence is heuristic and uncalibrated: a high score does not prove correctness. These limitations remain visible; the frozen pipeline was not modified to improve held-out scores.

The bounded continuation completed two held-out drafts, then stopped on a ninth Qwen verifier failure. One unattempted question, one transient protocol failure and one daily-quota failure remain eligible only after provider capacity is established. The original eight known Qwen verifier failures were not replayed: provider errors reported a 1,000 TPM limit while account headers and the user-inspected dashboard showed 8,000 TPM. This diagnostic discrepancy remains unresolved. No billing or model changes are used to bypass it.
