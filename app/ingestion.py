"""Only explicitly uploaded documents or the allowlisted sample KB are ingested."""
from pathlib import Path
from app.chunking import chunk_document
from app.config import MAX_BYTES

def extract_chunks(name: str, data: bytes, kb_id: str) -> list[dict]:
    if '/' in name or '\\' in name or Path(name).name != name:
        raise ValueError('Use a simple filename without directory components.')
    suffix = Path(name).suffix.lower()
    if suffix not in {'.md', '.txt', '.pdf'} or not data or len(data) > MAX_BYTES:
        raise ValueError('Upload a nonempty Markdown, TXT or text PDF up to 10 MB.')
    if suffix != '.pdf':
        text = data.decode('utf-8-sig')
        if not text.strip():
            raise ValueError('Document has no text.')
        return chunk_document(text, name, kb_id)
    import pymupdf
    chunks = []
    try:
        document = pymupdf.open(stream=data, filetype='pdf')
    except (pymupdf.FileDataError, pymupdf.EmptyFileError) as exc:
        raise ValueError('This file is not a readable PDF.') from exc
    with document:
        if document.is_encrypted or len(document) > 200:
            raise ValueError('Encrypted PDFs and PDFs over 200 pages are unsupported.')
        for page in document:
            chunks.extend(chunk_document(page.get_text(), name, kb_id, page.number+1))
    if not chunks:
        raise ValueError('PDF has no extractable text; OCR is not supported.')
    return chunks
