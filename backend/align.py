"""
Forced alignment: where each syllable of a phrase starts, given the target text.

Used only to cut multi-word phrases into syllables for the tone check (single words aren't cut).
A wav2vec2 CTC model gives, for every ~20 ms of audio, how likely each letter is. Because we know
what the learner was asked to say, we line the target letters up with the audio (Viterbi CTC
alignment) and read off where each syllable starts. This finds boundaries even in connected speech
with no pause, where the energy-dip method has to guess, and it does not depend on what PhoWhisper
heard.

Model: nguyenvulebinh/wav2vec2-base-vietnamese-250h (95M params, CC BY-NC 4.0 - research use only;
cite it). Loaded from ALIGN_MODEL_DIR if that folder exists, otherwise downloaded from Hugging Face.

    from align import align_words
    align_words("attempt.wav", ["đắt", "quá"])
    -> [{"word": "đắt", "start_s": 0.61, "end_s": 0.72, "vowel_start_s": 0.64, "confidence": 0.93}, ...]
"""
import os
import unicodedata
from functools import lru_cache
from pathlib import Path

import numpy as np

MODEL_ID = "nguyenvulebinh/wav2vec2-base-vietnamese-250h"
ALIGN_MODEL_DIR = Path(os.getenv(
    "ALIGN_MODEL_DIR", Path(__file__).resolve().parent.parent.parent / "models" / "wav2vec2-vi-250h"))
SR = 16000
VOWELS = set("aăâeêioôơuưy")


class AlignError(RuntimeError):
    """The phrase could not be aligned (no model, no usable letters, audio too short...)."""


@lru_cache(maxsize=1)
def _load():
    """Model + processor, loaded once, on the CPU (the Mac GPU path crashes in this transformers)."""
    import torch
    from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
    source = str(ALIGN_MODEL_DIR) if ALIGN_MODEL_DIR.is_dir() else MODEL_ID
    processor = Wav2Vec2Processor.from_pretrained(source)
    model = Wav2Vec2ForCTC.from_pretrained(source).eval()
    torch.set_grad_enabled(False)
    return processor, model


def warm_up():
    """Load the model now (called at server start-up) so the first phrase isn't slow."""
    _load()


def _letters(word):
    """Letters of a syllable, lower case, precomposed (NFC): 'Đắt' -> ['đ', 'ắ', 't']."""
    return list(unicodedata.normalize("NFC", word.lower()))


def _token_ids(words, vocab, delimiter):
    """Letter ids for the whole phrase, which word each belongs to (-1 = gap between words), and
    the letter itself. A letter missing from the vocabulary is tried without its marks, then skipped."""
    ids, owner, chars = [], [], []
    for w, word in enumerate(words):
        if w > 0 and delimiter is not None:
            ids.append(vocab[delimiter])
            owner.append(-1)
            chars.append(None)
        found = 0
        for ch in _letters(word):
            key = ch if ch in vocab else unicodedata.normalize("NFD", ch)[0]
            if key in vocab:
                ids.append(vocab[key])
                owner.append(w)
                chars.append(ch)
                found += 1
        if found == 0:
            raise AlignError(f"no alignable letters in {word!r}")
    return ids, owner, chars


def _viterbi(logp, ids, blank):
    """Most likely CTC path that spells `ids` in order. Returns, for each letter, (first frame,
    last frame, mean probability). Standard CTC forced alignment over the extended label sequence
    blank, l1, blank, l2, ..., blank."""
    T = logp.shape[0]
    ext = [blank]
    for i in ids:
        ext += [i, blank]
    S = len(ext)
    if T < len(ids):
        raise AlignError("recording too short for the phrase")
    NEG = -1e30
    # skipping a blank is only allowed between two different letters
    can_skip = np.array([s >= 2 and ext[s] != blank and ext[s] != ext[s - 2] for s in range(S)])
    score = np.full((T, S), NEG)
    back = np.zeros((T, S), dtype=np.int8)       # 0 = stay, 1 = from s-1, 2 = from s-2
    score[0, 0] = logp[0, ext[0]]
    score[0, 1] = logp[0, ext[1]]
    for t in range(1, T):
        prev = score[t - 1]
        stay = prev
        step = np.concatenate(([NEG], prev[:-1]))
        skip = np.concatenate(([NEG, NEG], prev[:-2]))
        skip = np.where(can_skip, skip, NEG)
        best = np.argmax(np.stack([stay, step, skip]), axis=0)
        score[t] = np.choose(best, [stay, step, skip]) + logp[t, ext]
        back[t] = best
    s = S - 1 if score[T - 1, S - 1] >= score[T - 1, S - 2] else S - 2
    if score[T - 1, s] <= NEG / 2:
        raise AlignError("no alignment path")
    path = []
    for t in range(T - 1, -1, -1):
        path.append(s)
        s -= int(back[t, s])
    path.reverse()

    spans = {}
    for t, s in enumerate(path):
        if s % 2 == 1:                            # a letter (odd positions), not a blank
            k = s // 2
            first, last, probs = spans.get(k, (t, t, []))
            probs.append(float(np.exp(logp[t, ext[s]])))
            spans[k] = (min(first, t), t, probs)
    return [(spans[k][0], spans[k][1], float(np.mean(spans[k][2]))) if k in spans else None
            for k in range(len(ids))]


def align_words(wav_path, words):
    """Start/end time (s), vowel start (s) and confidence (0-1) of each word in `words`."""
    import librosa
    import torch
    processor, model = _load()
    audio, _ = librosa.load(str(wav_path), sr=SR, mono=True)
    inputs = processor(audio, sampling_rate=SR, return_tensors="pt")
    logits = model(inputs.input_values).logits[0]
    logp = torch.log_softmax(logits, dim=-1).numpy()
    sec_per_frame = len(audio) / SR / logp.shape[0]

    tok = processor.tokenizer
    vocab = tok.get_vocab()
    blank = tok.pad_token_id
    delimiter = getattr(tok, "word_delimiter_token", None)
    if delimiter not in vocab:
        delimiter = None
    ids, owner, chars = _token_ids(words, vocab, delimiter)
    spans = _viterbi(logp, ids, blank)

    out = []
    for w, word in enumerate(words):
        mine = [(sp, ch) for sp, o, ch in zip(spans, owner, chars) if o == w and sp]
        if not mine:
            raise AlignError(f"{word!r} could not be placed")
        first = min(sp[0] for sp, _ in mine)
        last = max(sp[1] for sp, _ in mine)
        vowel = next((sp[0] for sp, ch in mine if _is_vowel(ch)), first)
        out.append({"word": word,
                    "start_s": round(first * sec_per_frame, 3),
                    "end_s": round((last + 1) * sec_per_frame, 3),
                    "vowel_start_s": round(vowel * sec_per_frame, 3),
                    "confidence": round(float(np.mean([sp[2] for sp, _ in mine])), 3)})
    return out


def _is_vowel(ch):
    return ch is not None and unicodedata.normalize("NFD", ch)[0] in VOWELS


if __name__ == "__main__":
    import json
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from tone_features import syllables_from_text
    if len(sys.argv) != 3:
        sys.exit("usage: python align.py recording.wav 'Đắt quá!'")
    print(json.dumps(align_words(sys.argv[1], syllables_from_text(sys.argv[2])), ensure_ascii=False, indent=2))
