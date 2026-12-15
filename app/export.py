"""Update only mapped response cells in a copy of the original file."""
import csv
import io
import math
from pathlib import Path
from openpyxl import load_workbook
from app.questionnaire import is_binary
from app.review import get_response_value
from app.validation import citation_problem

def safe_cell(text: str) -> str:
    return "'" + text if text.lstrip().startswith(('=', '+', '-', '@', '\t', '\r')) else text

def export_questionnaire(original: bytes, filename: str, answers: list[dict], draft: bool = False) -> bytes:
    if not draft and any(a.get('review_status') != 'approved' for a in answers):
        raise ValueError('Every answer needs approval. Download a labelled draft instead.')
    excel = Path(filename).suffix.lower() == '.xlsx'
    if excel:
        book = load_workbook(io.BytesIO(original))
    else:
        rows = list(csv.reader(io.StringIO(original.decode('utf-8-sig'))))
    for answer in answers:
        q = answer['question_data']
        result = answer.get('result') or {}
        generated = result.get('generated', {})
        text = answer.get('human_answer', generated.get('answer', ''))
        state = answer.get('review_status', 'pending')
        chunks = {c['chunk_id']: c for c in result.get('evidence', [])}
        kb_id = next(iter(chunks.values()))['kb_id'] if chunks else ''
        valid_citations = [c for c in generated.get('citations', []) if not citation_problem(c, chunks, kb_id)]
        omitted = len(generated.get('citations', []))-len(valid_citations)
        citations = '\n'.join(f"{c['document_id']} §{c['section_id']}: {c['quote']}" for c in valid_citations)
        comment = f"{'DRAFT; ' if draft else ''}{state}; {generated.get('answerability', 'not processed')}"
        if answer.get('human_edited'):
            comment += '; Human edited; changes are not AI verified'
        if answer.get('error'):
            comment += '; Processing error'
        if answer.get('stale'):
            comment += '; STALE: source documents changed; regenerate before approval'
        if generated.get('missing_information'):
            comment += '; Missing information: ' + '; '.join(generated['missing_information'])
        if generated.get('warnings'):
            comment += '; Warnings: ' + '; '.join(generated['warnings'])
        if result.get('issues'):
            comment += '; AI validation notices: ' + '; '.join(result['issues'])
        if omitted:
            comment += f'; {omitted} invalid AI citation(s) omitted'
        if is_binary(q):
            value = get_response_value(answer)
            if not draft and value is None:
                raise ValueError('Select categorical response values before final export.')
            comment += '; Explanation: ' + text
            text = value or ''
        values = {'answer': text, 'evidence': citations, 'comments': comment}
        required_height = 0
        for key, value in values.items():
            column = q['columns'][key]
            if excel:
                sheet = book[q['worksheet']]
                cell = sheet.cell(q['row'], column+1, safe_cell(value))
                if cell.alignment.wrap_text and value:
                    width = sheet.column_dimensions[cell.column_letter].width or 13
                    # Approximate wrapped lines using Excel character widths; never shrink.
                    lines = sum(max(1, math.ceil(len(line)/max(1, width-2))) for line in value.split('\n'))
                    required_height = max(required_height, lines * (cell.font.sz or 11) * 1.3 + 4)
            else:
                row = rows[q['row']-1]
                row.extend([''] * max(0, column+1-len(row)))
                row[column] = safe_cell(value)
        if excel and required_height:
            row = book[q['worksheet']].row_dimensions[q['row']]
            original_height = row.height or book[q['worksheet']].sheet_format.defaultRowHeight or 15
            if required_height > original_height:
                row.height = min(409, required_height)
    if excel:
        output = io.BytesIO()
        book.save(output)
        return output.getvalue()
    output = io.StringIO(newline='')
    csv.writer(output).writerows(rows)
    return output.getvalue().encode('utf-8-sig')
