"""Evidence heuristic; not a calibrated probability."""
from app.config import HIGH_CONFIDENCE, MEDIUM_CONFIDENCE
def assess(answer, evidence: list[dict], issues: list[str], verification, citation_issues: list[str] | None = None) -> dict:
    provenance = issues if citation_issues is None else citation_issues
    valid = not provenance and (bool(answer.citations) or answer.answerability == 'insufficient_evidence')
    claim_issues = [issue for issue in issues if issue not in provenance]
    support = verification.claims_supported and not verification.issues and not claim_issues
    parts = answer.question_parts
    complete = verification.complete and answer.answerability == 'supported' and not answer.missing_information and bool(parts) and all(p.supported for p in parts)
    relevance = max((max(0, min(1, c.get('dense_score', 0))) for c in evidence), default=0)
    # Coverage is verifier-reported coverage, not ground truth or an independently measured fact count.
    coverage = sum(p.supported for p in parts)/len(parts) if parts else 0
    if not verification.complete:
        coverage = min(coverage, 0.5)
    signals = {'coverage': coverage, 'retrieval_relevance': relevance, 'citation_validity': float(valid),
               'claim_support': float(support), 'completeness': float(complete)}
    score = round(25*coverage + 15*relevance + 25*valid + 25*support + 10*complete)
    if not valid or not support:
        score = min(score, 59)
    if answer.answerability != 'supported':
        score = min(score, 59)
    if not complete:
        score = min(score, HIGH_CONFIDENCE-1)
    return {'score': score, 'level': 'high' if score >= HIGH_CONFIDENCE else 'medium' if score >= MEDIUM_CONFIDENCE else 'low',
            'signals': signals, 'explanation': 'Heuristic: 25% coverage, 15% dense relevance, 25% citation validity, '
            '25% separate LLM claim verification, 10% completeness. LLM verification can be wrong.',
            'needs_review': score < HIGH_CONFIDENCE or not complete or bool(issues)}
