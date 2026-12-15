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

50/60 completed drafts: 37/40 development, 13/20 held-out. Ten Qwen verification errors remain; no question is unattempted. Processing coverage is 83.33%.

| Measure | Observed result |
|---|---:|
| Citation provenance validity | 96.36% |
| Citation semantic support | 93.64% |
| Required-fact coverage | 68.35% |
| Strict full-rubric correctness | 20/50 = 40.00% |
| Correct-reviewed fraction across all questions | 20/60 = 33.33% |
| Unsupported-claim rate | 8/156 = 5.13% |
| Fabricated certifications | Zero among reviewed outputs |
| Mean latest per-question processing time | 162.20 seconds |

Latency includes pacing, retries and host waits. It is not isolated model inference time. Counts are partial; missing outputs are not scored as successful answers.

Fact-level reviews are **Codex-assisted implementation-assistant evaluations, not independent human validation**. Reviews identify required facts, qualifiers, claim support and citation semantics. Each annotation is tied to the actual generated-answer SHA-256; stale annotations are not credited. The public metrics are aggregate summaries of private assessment runs. Unit tests use synthetic fixtures and do not depend on excluded answer keys. Reproducing the full benchmark requires authorized private ground truth, split files, saved outputs, annotations and provider access; the public repository alone cannot reproduce those private benchmark results.

## Abstentions and known failures

Six correct abstentions, one false abstention: precision 85.71%, recall across all ten expected unanswerable questions 60%. All ten checks have not passed. Remaining capacity-blocked items are not evidence abstentions.

Reviewed weaknesses include missing scope/time qualifiers, inferred support beyond the cited passage, a false abstention despite available evidence, invalid ellipsized quotations and hyphen normalization mismatches. Numeric validation can misinterpret evidence-label digits. Confidence is heuristic and uncalibrated: a high score does not prove correctness. These limitations remain visible; the frozen pipeline was not modified to improve held-out scores.

The run is concluded at 50/60 saved drafts, with all sixty questions attempted. The final continuation saved two new drafts and stopped when TPR-02 verification rejected 1,206 tokens against a reported 1,000-TPM limit despite 8,000-TPM response headers. The nine known failures were not replayed. Ten Qwen verification errors remain; no further calls or retries are scheduled. See [provider diagnostics](PROVIDER_LIMITS.md).

## Final split answer metrics

All reviewed drafts are hash-bound implementation-assistant evaluations. Completeness below means required-fact coverage, including required qualifiers.

| Split | Saved / expected | Strict correctness among reviewed | Required-fact completeness | Semantic citation support | Unsupported claims |
|---|---:|---:|---:|---:|---:|
| Development | 37/40 | 19/37 = 51.35% | 79/112 = 70.54% | 77/80 = 96.25% | 4/110 = 3.64% |
| Held-out | 13/20 | 1/13 = 7.69% | 29/46 = 63.04% | 26/30 = 86.67% | 4/46 = 8.70% |
| Overall | 50/60 | 20/50 = 40.00% | 108/158 = 68.35% | 103/110 = 93.64% | 8/156 = 5.13% |

The two latest outputs were reviewed against the unchanged fact-level rubric. One covered all four required facts with a valid quotation and no unsupported claims; the other covered its three required facts but introduced an unsupported applicability inference, so it was not counted fully correct. No answer was edited or automatically approved to improve evaluation scores.
