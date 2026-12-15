"""Offline evaluation only. Never imported by app. Default: development split.

Semantic metrics require a human-reviewed annotations file; no keyword accuracy proxy.
"""
import argparse
import hashlib
import json
from pathlib import Path
from statistics import mean
from collections import Counter
from app.ingestion import extract_chunks
from app.questionnaire import parse_questionnaire
from app.retrieval import keyword_search, fuse

ROOT = Path(__file__).resolve().parents[1]

def answer_fingerprint(generated: dict) -> str:
    return hashlib.sha256(json.dumps(generated, sort_keys=True).encode()).hexdigest()

def selected_truth(split: str):
    splits = json.loads((ROOT/'dataset/evaluation/evaluation_split.json').read_text(encoding='utf-8'))
    identifiers = set(splits[split]) if split != 'overall' else set(splits['development'] + splits['held_out'])
    truth = json.loads((ROOT/'dataset/evaluation/evaluation_ground_truth.json').read_text(encoding='utf-8'))
    return [q for q in truth['questions'] if q['question_id'] in identifiers]

def configuration_hash() -> str:
    paths = sorted((ROOT/'app').glob('*.py')) + [ROOT/'requirements.txt', ROOT/'requirements-lock.txt']
    from app.config import MODEL, VERIFY_MODEL, INDEX, DENSE_K, BM25_K, EVIDENCE_K, SAMPLE_KB, HIGH_CONFIDENCE, MEDIUM_CONFIDENCE
    import os
    settings = json.dumps({'model': MODEL, 'verify_model': VERIFY_MODEL, 'index': INDEX, 'dense_k': DENSE_K, 'bm25_k': BM25_K,
                           'evidence_k': EVIDENCE_K, 'tpm_budget': os.getenv('GROQ_TPM_BUDGET', '7500'),
                           'reasoning_effort': os.getenv('GROQ_REASONING_EFFORT', 'low'),
                           'max_completion_tokens': os.getenv('GROQ_MAX_COMPLETION_TOKENS', '4000')}, sort_keys=True)
    settings += json.dumps({'high': HIGH_CONFIDENCE, 'medium': MEDIUM_CONFIDENCE}, sort_keys=True)
    corpus = b''.join(p.read_bytes() for p in sorted(SAMPLE_KB.glob('*.md')))
    return hashlib.sha256(b''.join(p.read_bytes() for p in paths)+settings.encode()+corpus).hexdigest()

def retrieval_evaluation(truth, kb_id=None):
    from app import database as db
    from app.main import owner
    import os
    if kb_id:
        kb = db.get(kb_id, owner(os.getenv('WORKSPACE_TOKEN', '')), 'kb')
        chunks = kb['chunks']
    else:
        chunks = [c for p in sorted((ROOT/'dataset/knowledge_base').glob('*.md'))
                  for c in extract_chunks(p.name, p.read_bytes(), 'offline')]
    results = []
    for question in truth:
        expected = {(s['document_id'], str(s['section'])) for s in question['expected_source_sections']}
        keyword = keyword_search(question['question'], chunks, 10)
        rankings = {'bm25': keyword}
        if kb_id:
            from app.embeddings import embed
            from app.pinecone_store import search_chunks
            current = {c['chunk_id'] for c in chunks}
            dense = [c for c in search_chunks(embed([question['question']])[0], kb_id, 20)
                     if c['chunk_id'] in current][:10]
            rankings.update(dense=dense, hybrid=fuse(dense, keyword, 10))
        row = {'question_id': question['question_id'], 'answerable': question['answerable'], 'rankings': rankings}
        for method, ranking in rankings.items():
            retrieved = {(c['document_id'], c['section_id']) for c in ranking}
            row[method+'_recall'] = len(expected & retrieved)/len(expected) if expected else None
            at8 = {(c['document_id'], c['section_id']) for c in ranking[:8]}
            row[method+'_recall_at8'] = len(expected & at8)/len(expected) if expected else None
        results.append(row)
    methods = ['bm25'] + (['dense', 'hybrid'] if kb_id else [])
    return {'per_question': results, 'recall': {method: mean([r[method+'_recall'] for r in results
             if r[method+'_recall'] is not None]) for method in methods},
            'recall_at8': {method: mean([r[method+'_recall_at8'] for r in results
                         if r[method+'_recall_at8'] is not None]) for method in methods},
            'k': {'bm25': 10, 'dense': 10, 'hybrid': 10},
            'definition': 'Macro mean expected (document,section) recall on questions with expected sections.'}

def answer_metrics(truth, answers, annotations):
    selected_ids = {q['question_id'] for q in truth}
    by_id = {a['question_data']['question_id']: a for a in answers
             if a['question_data']['question_id'] in selected_ids}
    rows, errors, predictions = [], 0, []
    provider_errors = 0
    valid_count, citation_count = 0, 0
    from app.schemas import GeneratedAnswer
    from app.validation import validate
    for question in truth:
        answer = by_id.get(question['question_id'])
        if not answer or answer.get('status') in {'error', 'pending', 'processing'} or not answer.get('result'):
            errors += 1
            provider_errors += bool(answer and answer.get('status') == 'error')
            continue
        result = answer['result']
        generated = GeneratedAnswer.model_validate(result['generated'])
        predictions.append((question['answerable'], generated.answerability == 'insufficient_evidence'))
        for citation in generated.citations:
            citation_count += 1
            cited = generated.model_copy(update={'citations': [citation], 'supported_facts': [], 'question_parts': [], 'answer': '',
                                                 'answerability': 'insufficient_evidence'})
            kb_id = result['evidence'][0]['kb_id'] if result['evidence'] else ''
            valid_count += not validate(cited, result['evidence'], kb_id)
        note = annotations.get(question['question_id'])
        if note:
            if not note.get('answer_sha256') or note['answer_sha256'] == answer_fingerprint(result['generated']):
                rows.append(note)
    tp = sum(not expected and abstained for expected, abstained in predictions)
    predicted = sum(abstained for _, abstained in predictions)
    expected = sum(not q['answerable'] for q in truth)
    completed = len(predictions)
    semantic = None
    if rows:
        semantic = {
            'reviewed_count': len(rows), 'reviewer_types': sorted({r.get('reviewer_type', 'human') for r in rows}),
            'answer_correctness': mean(r['correct'] for r in rows),
            'correct_reviewed_over_all_expected': sum(r['correct'] for r in rows)/len(truth),
            'required_fact_coverage': sum(r['facts_covered'] for r in rows)/max(1, sum(r['facts_total'] for r in rows)),
            'citation_semantic_support': sum(r['citations_supported'] for r in rows)/max(1, sum(r['citations_total'] for r in rows)),
            'unsupported_claim_rate': sum(r['unsupported_claims'] for r in rows)/max(1, sum(r['claims_total'] for r in rows)),
            'fabricated_certification_count': sum(r['fabricated_certifications'] for r in rows)}
    return {'expected_questions': len(truth), 'completed': completed, 'provider_or_missing_errors': errors,
            'provider_or_missing_error_rate': errors/len(truth),
            'terminal_errors': provider_errors, 'unfinished_or_missing': errors-provider_errors,
            'failure_reasons': dict(Counter(a.get('failure_reason') or 'unspecified' for a in by_id.values() if a.get('status') == 'error')),
            'provider_http_error_count': sum(a.get('status') == 'error' and a.get('provider_status') is not None for a in by_id.values()),
            'processing_error_rate_over_expected': provider_errors/len(truth),
            'processing_error_rate_over_finished_attempts': provider_errors/(completed+provider_errors)
                if completed+provider_errors else None,
            'abstention_precision': tp/predicted if predicted else None,
            'abstention_recall_including_failures': tp/expected if expected else None,
            'citation_provenance_validity': valid_count/citation_count if citation_count else None,
            'average_latency_seconds': mean([a['latency_seconds'] for a in by_id.values() if a.get('latency_seconds') is not None and a.get('status') not in {'pending', 'processing'}])
                if any(a.get('latency_seconds') is not None and a.get('status') not in {'pending', 'processing'} for a in by_id.values()) else None,
            'semantic_metrics': semantic,
            'note': 'Semantic metrics depend on the explicitly labelled reviewer type; they are not deterministic correctness measurements. Errors are not abstentions.'}

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--split', choices=['development', 'held_out', 'overall'], default='development')
    parser.add_argument('--kb-id', help='Enable actual Pinecone dense/hybrid comparison')
    parser.add_argument('--answers', type=Path, help='API answer JSON saved locally')
    parser.add_argument('--annotations', type=Path, help='Independent human semantic annotations keyed by question ID')
    parser.add_argument('--freeze', type=Path, default=ROOT/'evals/frozen_config.json')
    parser.add_argument('--output', type=Path, default=ROOT/'evals/results_development.json')
    args = parser.parse_args()
    current_hash = configuration_hash()
    if args.split != 'development':
        if not args.freeze.exists() or json.loads(args.freeze.read_text(encoding='utf-8'))['sha256'] != current_hash:
            parser.error('Freeze final app configuration first with python -m evals.freeze; do not tune after held-out evaluation.')
    truth = selected_truth(args.split)
    report = {'split': args.split, 'config_sha256': current_hash, 'retrieval': retrieval_evaluation(truth, args.kb_id)}
    if args.answers:
        annotations = json.loads(args.annotations.read_text(encoding='utf-8')) if args.annotations else {}
        report['answers'] = answer_metrics(truth, json.loads(args.answers.read_text(encoding='utf-8')), annotations)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2), encoding='utf-8')
    print(json.dumps({'split': args.split, 'recall': report['retrieval']['recall'], 'output': str(args.output)}, indent=2))
