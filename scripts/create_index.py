"""Explicit one-time setup; no deletions, no paid-region selection."""
from app.config import INDEX
from app.pinecone_store import connect_to_pinecone, validate_index

if __name__ == '__main__':
    from pinecone import ServerlessSpec
    client = connect_to_pinecone()
    if INDEX not in client.list_indexes().names():
        client.create_index(name=INDEX, dimension=384, metric='cosine',
                            spec=ServerlessSpec(cloud='aws', region='us-east-1'))
        print('Creation requested; wait for ready status, then rerun validation.')
    else:
        validate_index()
        print('Existing index validated; nothing deleted.')
