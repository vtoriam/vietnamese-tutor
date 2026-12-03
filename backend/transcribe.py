"""Transcribe Vietnamese audio with PhoWhisper, with optional token confidence.

Usage:
    python transcribe.py audio.wav                  # prints the transcript
    python transcribe.py audio.wav --details        # adds token confidence
    python transcribe.py audio.wav --json           # everything as JSON
    python transcribe.py audio.wav --model vinai/PhoWhisper-medium

From other code:
    from transcribe import transcribe, analyse
    text = transcribe("audio.wav")        # returns a string
    info = analyse("audio.wav")           # returns a dict (see analyse)

Needs: pip install transformers torch librosa
"""
import argparse
import json
import math
import os
import sys
from functools import lru_cache

os.environ.setdefault("PYTORCH_ENABLE_MPS_FALLBACK", "1")   # ops the Mac GPU lacks run on the CPU
import librosa
import torch
from transformers import AutoModelForSpeechSeq2Seq, AutoProcessor

DEFAULT_MODEL = "vinai/PhoWhisper-small"
SAMPLE_RATE = 16000       # Whisper models need 16 kHz mono
MAX_NEW_TOKENS = 64      # plenty for 5 s of Vietnamese; caps runaway generation
LOW_CONFIDENCE = 0.6      # token probability below this is marked "low"


# Where PhoWhisper runs: "auto" (default) = NVIDIA GPU, else the Mac GPU (Apple Silicon), else CPU.
# Set ASR_DEVICE=cpu to force the CPU. If the GPU fails on a recording, that recording is redone on
# the CPU and the CPU is used from then on, so a GPU problem never breaks an attempt.
ASR_DEVICE = os.getenv("ASR_DEVICE", "auto")
_FALLEN_BACK = False


def _pick_device():
    if _FALLEN_BACK or ASR_DEVICE == "cpu":
        return "cpu"
    if ASR_DEVICE != "auto":
        return ASR_DEVICE
    if torch.cuda.is_available():
        return "cuda"
    if getattr(torch.backends, "mps", None) and torch.backends.mps.is_available():
        return "mps"
    return "cpu"


@lru_cache(maxsize=4)
def _load(model_id, device):
    """Load once per device and reuse. Loading is slow, so never do it per request."""
    processor = AutoProcessor.from_pretrained(model_id)
    model = AutoModelForSpeechSeq2Seq.from_pretrained(model_id).to(device).eval()
    return processor, model, device


def analyse(audio_path, model_id=DEFAULT_MODEL):
    """Return a dict: text, tokens (each with confidence), mean_confidence, min_confidence."""
    global _FALLEN_BACK
    device = _pick_device()
    try:
        return _analyse(audio_path, model_id, device)
    except Exception as exc:
        if device == "cpu":
            raise
        print(f"warning: PhoWhisper failed on {device} ({exc}) - using the CPU from now on", file=sys.stderr)
        _FALLEN_BACK = True
        return _analyse(audio_path, model_id, "cpu")


def asr_device():
    """The device PhoWhisper is using now (for the timing log)."""
    return _pick_device()


def _analyse(audio_path, model_id, device):
    processor, model, device = _load(model_id, device)
    speech, _ = librosa.load(audio_path, sr=SAMPLE_RATE, mono=True)

    inputs = processor(speech, sampling_rate=SAMPLE_RATE, return_tensors="pt").to(device)
    with torch.no_grad():
        out = model.generate(
            inputs.input_features,
            language="vi",
            task="transcribe",
            return_dict_in_generate=True,
            output_scores=True,
            # Recordings are at most 5 s (about 20 syllables). Without a cap, Whisper can loop on a
            # short or noisy clip and write hundreds of tokens, which takes minutes on a CPU.
            max_new_tokens=MAX_NEW_TOKENS,
            no_repeat_ngram_size=3,       # stops "xin chào xin chào xin chào ..." loops
        )
    text = processor.batch_decode(out.sequences, skip_special_tokens=True)[0].strip()

    # Log probability of each token the model chose.
    logp = model.compute_transition_scores(
        out.sequences, out.scores, normalize_logits=True
    )[0]
    # The scores only cover generated tokens, so take that many from the end.
    generated = out.sequences[0][-logp.shape[0]:]

    tokens = []
    word_groups = []                      # [token ids, probabilities] per word
    for token_id, lp in zip(generated.tolist(), logp.tolist()):
        piece = processor.tokenizer.decode([token_id], skip_special_tokens=False)
        if piece.startswith("<|"):  # control tokens
            continue
        p = math.exp(lp)
        tokens.append({"token": piece.strip(), "confidence": round(p, 3), "low": p < LOW_CONFIDENCE})
        if piece.startswith(" ") or not word_groups:   # a leading space starts a new word
            word_groups.append([[], []])
        word_groups[-1][0].append(token_id)
        word_groups[-1][1].append(p)

    # How sure the model was about each word (its least certain piece), punctuation-only words dropped.
    words = []
    for ids, probs in word_groups:
        word = processor.tokenizer.decode(ids, skip_special_tokens=True).strip()
        if word.strip(".,!?;:\"' "):
            words.append({"word": word, "confidence": round(min(probs), 3)})

    probs = [t["confidence"] for t in tokens]
    return {
        "text": text,
        "tokens": tokens,
        "words": words,
        "mean_confidence": round(sum(probs) / len(probs), 3) if probs else None,
        "min_confidence": min(probs) if probs else None,
    }


def warm_up(model_id=DEFAULT_MODEL):
    """Load the model and run it once on 1 s of silence (server start-up), so the first learner
    recording isn't slow. A GPU that fails here is swapped for the CPU before anyone records."""
    import tempfile
    import numpy as np
    import soundfile as sf
    with tempfile.NamedTemporaryFile(suffix=".wav") as f:
        sf.write(f.name, np.zeros(SAMPLE_RATE, dtype=np.float32), SAMPLE_RATE)
        analyse(f.name, model_id)
    return _pick_device()


def transcribe(audio_path, model_id=DEFAULT_MODEL):
    """Return the transcription of the audio file as a string."""
    return analyse(audio_path, model_id)["text"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Transcribe Vietnamese audio with PhoWhisper")
    parser.add_argument("audio", help="path to an audio file")
    parser.add_argument("--model", default=DEFAULT_MODEL, help="Hugging Face model id")
    parser.add_argument("--details", action="store_true", help="also print token confidence")
    parser.add_argument("--json", action="store_true", help="print everything as JSON")
    args = parser.parse_args()

    if args.json:
        print(json.dumps(analyse(args.audio, args.model), ensure_ascii=False, indent=2))
    elif args.details:
        info = analyse(args.audio, args.model)
        print(info["text"])
        print("\n=== TOKEN CONFIDENCE ===")
        for t in info["tokens"]:
            flag = "  <-- low confidence" if t["low"] else ""
            print(f"'{t['token']}' | {t['confidence'] * 100:.1f}%{flag}")
        print(f"\nmean {info['mean_confidence']} | min {info['min_confidence']}")
    else:
        print(transcribe(args.audio, args.model))