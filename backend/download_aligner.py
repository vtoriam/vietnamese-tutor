"""One-off: download the forced-alignment model into vietnam/models/ (outside the repo).

    cd backend && source .venv/bin/activate && python download_aligner.py
"""
from align import ALIGN_MODEL_DIR, MODEL_ID
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor

ALIGN_MODEL_DIR.mkdir(parents=True, exist_ok=True)
Wav2Vec2Processor.from_pretrained(MODEL_ID).save_pretrained(ALIGN_MODEL_DIR)
Wav2Vec2ForCTC.from_pretrained(MODEL_ID).save_pretrained(ALIGN_MODEL_DIR)
print("saved to", ALIGN_MODEL_DIR)
