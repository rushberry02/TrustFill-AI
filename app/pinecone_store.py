"""Official vector SDK 7.3 integration. Never deletes indexes or namespaces."""
import os
from functools import lru_cache
from urllib.parse import quote
import httpx
from app.config import INDEX

@lru_cache(maxsize=1)
def connect_to_pinecone():
    from pinecone import Pinecone
    if not os.getenv('PINECONE_API_KEY'):
        raise RuntimeError('Configure PINECONE_API_KEY in the backend environment.')
    return Pinecone(api_key=os.environ['PINECONE_API_KEY'], pool_threads=2)

@lru_cache(maxsize=1)
def validate_index():
    from pinecone.db_data import Index
    from pinecone.config import OpenApiConfiguration
    from pinecone.core.openapi.db_control import API_VERSION
    key = os.getenv('PINECONE_API_KEY')
    if not key:
        raise RuntimeError('Configure PINECONE_API_KEY in the backend environment.')
    # SDK 7's high-level describe wrapper does not forward request timeouts.
    # Use the official control-plane REST endpoint with a bounded HTTPX timeout.
    try:
        response = httpx.get('https://api.pinecone.io/indexes/'+quote(INDEX, safe=''),
                            headers={'Api-Key': key, 'X-Pinecone-API-Version': API_VERSION},
                            timeout=httpx.Timeout(20, connect=5))
        response.raise_for_status()
        description = response.json()
    except (httpx.HTTPError, ValueError) as exc:
        raise RuntimeError('Pinecone index description unavailable within the request limit.') from exc
    if description['dimension'] != 384 or description['metric'] != 'cosine':
        raise ValueError('Pinecone index must be dimension 384 with cosine metric.')
    if not description['status']['ready']:
        raise RuntimeError('Pinecone index is not ready yet.')
    configuration = OpenApiConfiguration()
    configuration.retries = 1
    return Index(api_key=key, host=description['host'], openapi_config=configuration, pool_threads=2)

def upsert_chunks(chunks: list[dict], vectors: list[list[float]], namespace: str):
    index = validate_index()
    for start in range(0, len(chunks), 50):
        records = [{'id': c['chunk_id'], 'values': v, 'metadata': c}
                   for c, v in zip(chunks[start:start+50], vectors[start:start+50], strict=True)]
        index.upsert(vectors=records, namespace=namespace, _request_timeout=(5, 20))

def search_chunks(vector: list[float], namespace: str, top_k: int) -> list[dict]:
    result = validate_index().query(vector=vector, namespace=namespace, top_k=top_k,
                                    include_metadata=True, _request_timeout=(5, 20))
    return [dict(m.metadata, dense_score=float(m.score)) for m in result.matches]
