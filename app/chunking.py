"""Numbered Markdown sections retain source metadata; long chunks overlap."""
import hashlib
import re

def digest(text: str) -> str:
    return hashlib.sha256(text.encode('utf-8')).hexdigest()

def chunk_document(text: str, filename: str, kb_id: str, page: int | None = None) -> list[dict]:
    fields = dict(re.findall(r'^\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*$', text, re.M))
    heading = re.search(r'^#\s+(.+)', text, re.M)
    metadata = {'kb_id': kb_id, 'document_id': fields.get('Document ID', filename),
                'document_title': fields.get('Document Title', heading[1] if heading else filename),
                'source_filename': filename, 'document_version': fields.get('Version', ''),
                'effective_date': fields.get('Effective Date', ''), 'document_hash': digest(text)}
    if page is not None:
        metadata['page'] = page
    headings = list(re.finditer(r'^#{1,6}\s+(.+)$', text, re.M))
    boundaries = [(m.start(), m.end(), m[1]) for m in headings]
    if not boundaries or boundaries[0][0] > 0:
        boundaries.insert(0, (0, 0, 'Preamble'))
    chunks = []
    for i, (start, end, title) in enumerate(boundaries):
        body = text[end:boundaries[i+1][0] if i+1 < len(boundaries) else len(text)].strip()
        if not body:
            continue
        section = re.match(r'(\d+(?:\.\d+)*)\.?\s', title)
        for offset in range(0, len(body), 1400):
            content = body[offset:offset+1800]
            item = dict(metadata, section_id=section[1] if section else '', section_title=title,
                        text=content, content_hash=digest(content))
            item['chunk_id'] = digest(f'{kb_id}:{filename}:{page}:{title}:{offset}:{content}')
            chunks.append(item)
    return chunks
