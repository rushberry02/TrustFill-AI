"""Environment configuration; secrets stay in the backend."""
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()
ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = Path(os.getenv('DATA_DIR', str(ROOT / 'runtime'))).resolve()
DATA_DIR.mkdir(parents=True, exist_ok=True)
os.environ.setdefault('HF_HOME', str(DATA_DIR / 'huggingface'))
SAMPLE_KB = ROOT / 'dataset' / 'knowledge_base'
SAMPLE_QUESTIONS = ROOT / 'dataset' / 'questionnaires'
MODEL = os.getenv('GROQ_MODEL', 'openai/gpt-oss-120b')
VERIFY_MODEL = os.getenv('GROQ_VERIFY_MODEL', 'qwen/qwen3.8-27b')
INDEX = os.getenv('PINECONE_INDEX', 'trustfill-ai')
PUBLIC_DEMO = os.getenv('PUBLIC_DEMO', 'false').lower() == 'true'
MAX_BYTES = 10 * 1024 * 1024
DENSE_K = int(os.getenv('DENSE_K', '10'))
BM25_K = int(os.getenv('BM25_K', '10'))
EVIDENCE_K = int(os.getenv('EVIDENCE_K', '8'))
HIGH_CONFIDENCE = int(os.getenv('HIGH_CONFIDENCE', '85'))
MEDIUM_CONFIDENCE = int(os.getenv('MEDIUM_CONFIDENCE', '60'))
if not (60 <= MEDIUM_CONFIDENCE < HIGH_CONFIDENCE <= 100 and HIGH_CONFIDENCE >= 85):
    raise ValueError('Confidence thresholds require 60 <= medium < high <= 100, with high >= 85.')
