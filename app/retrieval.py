"""BM25 and dense ranks fused by reciprocal rank, never by raw score addition."""
import re
from rank_bm25 import BM25Okapi
from app.config import DENSE_K, BM25_K, EVIDENCE_K

def tokenize(text: str) -> list[str]:
    return re.findall(r'[a-z0-9]+', text.lower())

def keyword_search(question: str, chunks: list[dict], k: int = BM25_K) -> list[dict]:
    if not chunks:
        return []
    scores = BM25Okapi([tokenize(c.get('section_title', '')+' '+c['text']) for c in chunks]).get_scores(tokenize(question))
    return [dict(chunks[i], bm25_score=float(scores[i]))
            for i in sorted(range(len(chunks)), key=lambda i: scores[i], reverse=True)[:k] if scores[i] > 0]

def fuse(dense: list[dict], keyword: list[dict], k: int = EVIDENCE_K) -> list[dict]:
    scores, records = {}, {}
    for ranking in (dense, keyword):
        for rank, chunk in enumerate(ranking, 1):
            key = chunk['chunk_id']
            scores[key] = scores.get(key, 0) + 1 / (60 + rank)
            records[key] = {**records.get(key, {}), **chunk}
    return [dict(records[key], rrf_score=scores[key])
            for key in sorted(scores, key=scores.get, reverse=True)[:k]]

def retrieve(question: str, chunks: list[dict], namespace: str) -> dict:
    from app.embeddings import embed
    from app.pinecone_store import search_chunks
    # Match remote hits against current local chunk IDs, excluding obsolete source versions.
    current = {c['chunk_id'] for c in chunks}
    dense = [c for c in search_chunks(embed([question])[0], namespace, DENSE_K*2)
             if c['chunk_id'] in current and c['kb_id'] == namespace][:DENSE_K]
    keyword = keyword_search(question, chunks)
    return {'dense': dense, 'bm25': keyword, 'evidence': fuse(dense, keyword)}
