"""Detect headers on any sheet; retain original cell positions for export."""
import csv
import io
from pathlib import Path
from openpyxl import load_workbook
from app.config import MAX_BYTES

ALIASES = {
    'question_id': {'question id', 'id', 'question number'},
    'question': {'security question', 'question', 'question text'},
    'category': {'category', 'section'},
    'response_type': {'response type', 'type'},
    'answer': {'vendor response', 'response', 'answer'},
    'evidence': {'evidence / reference', 'evidence', 'reference', 'citations'},
    'comments': {'additional comments', 'comments', 'notes'},
}

def is_binary(question: dict) -> bool:
    return str(question.get('response_type', '')).casefold().replace(' ', '') in {'yes/no', 'yes-no', 'yesorno', 'boolean'}

def detect_headers(row) -> dict:
    return {key: i for i, value in enumerate(row) for key, names in ALIASES.items()
            if str(value or '').strip().lower() in names}

def parse_questionnaire(name: str, data: bytes) -> list[dict]:
    if not data or len(data) > MAX_BYTES:
        raise ValueError('Questionnaire must be nonempty and at most 10 MB.')
    suffix = Path(name).suffix.lower()
    if suffix == '.xlsx':
        # Reject decompression bombs before OpenPyXL reads the archive.
        import zipfile
        try:
            with zipfile.ZipFile(io.BytesIO(data)) as archive:
                if sum(x.file_size for x in archive.infolist()) > 50 * 1024 * 1024:
                    raise ValueError('Expanded workbook exceeds 50 MB.')
            workbook = load_workbook(io.BytesIO(data))
        except (zipfile.BadZipFile, KeyError, OSError) as exc:
            raise ValueError('This file is not a readable XLSX workbook.') from exc
        sheets = [(sheet.title, list(sheet.values)) for sheet in workbook]
    elif suffix == '.csv':
        sheets = [(None, list(csv.reader(io.StringIO(data.decode('utf-8-sig')))))]
    else:
        raise ValueError('Use .xlsx or UTF-8 .csv.')
    candidates = []
    required = {'question_id', 'question', 'answer', 'evidence', 'comments'}
    for sheet, rows in sheets:
        for header_row, row in enumerate(rows[:20]):
            mapping = detect_headers(row)
            if required <= mapping.keys():
                candidates.append((sheet, rows, header_row, mapping))
                break
    if len(candidates) != 1:
        raise ValueError('Expected one questionnaire sheet with ID, question, response, evidence and comments headers.')
    sheet, rows, header_row, mapping = candidates[0]
    questions, seen = [], set()
    for number, row in enumerate(rows[header_row+1:], header_row+2):
        if not any(v is not None and str(v).strip() for v in row):
            continue
        def value(key):
            i = mapping.get(key)
            return str(row[i] or '').strip() if i is not None and i < len(row) else ''
        identifier, question = value('question_id'), value('question')
        if not identifier or not question or identifier in seen:
            raise ValueError(f'Missing question/ID or duplicate ID at row {number}.')
        seen.add(identifier)
        questions.append({'question_id': identifier, 'question': question, 'category': value('category'),
                          'response_type': value('response_type'), 'worksheet': sheet, 'row': number,
                          'columns': mapping})
    if not questions or len(questions) > 1000:
        raise ValueError('Expected between 1 and 1000 questions.')
    return questions
