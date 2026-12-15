"""Load one 384-dimensional CPU embedding model lazily."""
from functools import lru_cache

RECIPE = 'section-heading-v1'

def embedding_text(chunk: dict) -> str:
    return chunk.get('section_title', '') + '\n' + chunk['text']

@lru_cache(maxsize=1)
def get_model():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2', device='cpu')

def embed(texts: list[str]) -> list[list[float]]:
    return get_model().encode(texts, normalize_embeddings=True).tolist()
