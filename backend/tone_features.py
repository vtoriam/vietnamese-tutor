"""
Vietnamese tone feature extraction (Northern dialect).
Pipeline: load+resample -> normalise -> segment -> pYIN -> normalise contour
          -> STFT H1-H2 -> HNR (Praat) -> compact summary for the LLM.

Handles single syllables, phrases and full sentences. Pass the target text
(punctuation is ignored) or the number of syllables; written Vietnamese
separates syllables with spaces, so syllables = words. The phrase is split at the
deepest energy dips between syllables and each syllable is analysed alone.

pip install librosa praat-parselmouth numpy scipy
Usage:
    python tone_features.py calib1.wav ... calib12.wav --target learner.wav
    python tone_features.py calib*.wav --target phrase.wav --text "xin chào"
    python tone_features.py calib*.wav --target phrase.wav --syllables 2
    python tone_features.py calib*.wav --target sent.wav --text "Xin chào, bạn khỏe không?"
"""
import argparse
import json
import os
import sys

import librosa
import numpy as np
import parselmouth
from scipy.signal import find_peaks

# How phrases are cut into syllables: "energy" (dips in loudness) or "align" (forced alignment to the
# target text, see align.py; falls back to energy if it fails). Learner and reference must match, so
# rebuild the reference (build_reference.py + compile_reference.py) after changing this.
#   auto (default): use the aligner only if its model is downloaded AND reference_align/ was built
#                   with the same method (checked from its settings); otherwise energy dips.
#   align: force the aligner (used when building reference_align/).   energy: never use it.
SEGMENTER = os.getenv("SEGMENTER", "auto")
PITCH_RESOLUTION = 0.25   # pYIN pitch grid in semitones: 0.25 is ~4x faster than the default 0.1 and
                          # changes contours by ~0.07 st on average (tolerance is 2 st)
SEGMENT_METHOD = "align+snap+rhyme"   # recorded in reference_align/ so a mismatched reference isn't used
# Tone is measured on the rhyme (vowel + ending), not the first consonant: a voiced consonant
# (b, đ, l, m, n, ng, v...) has its own pitch, e.g. đ pulls the start down, which isn't the tone.
# The aligner says where the vowel starts; the cut is placed a little before it (its letter
# timings run late). Voiceless consonants (t, ch, s...) carry no pitch, so they are left alone.
VOICED_ONSETS = {"b", "d", "đ", "g", "gh", "l", "m", "n", "ng", "ngh", "nh", "r", "v"}
RHYME_MARGIN_S = 0.03     # start the tone this long before the aligner's vowel
RHYME_MIN_S = 0.08        # keep at least this much of the syllable...
RHYME_MAX_CUT = 0.5       # ...and never cut more than half of it (a bad vowel time)
_HERE = os.path.dirname(os.path.abspath(__file__))


def reference_settings_match(settings):
    """True if a reference was built with the current segmentation and pitch settings."""
    return (settings or {}).get("segmenter") == SEGMENT_METHOD and \
        float((settings or {}).get("pitch_resolution", 0.1)) == PITCH_RESOLUTION


_ACTIVE = None


def segmenter_in_use():
    """'align' or 'energy' - decided once. Learner recordings and the reference must match."""
    global _ACTIVE
    if _ACTIVE is None:
        _ACTIVE = "energy"
        if SEGMENTER in ("align", "auto"):
            try:
                from align import ALIGN_MODEL_DIR
                model_ok = ALIGN_MODEL_DIR.is_dir()
            except Exception:
                model_ok = False
            ref = os.path.join(_HERE, "reference_align", "reference_final.json")
            ref_ok = False
            if os.path.exists(ref):
                with open(ref, encoding="utf-8") as f:
                    ref_ok = reference_settings_match(json.load(f).get("settings"))
            if SEGMENTER == "align" and model_ok:
                _ACTIVE = "align"                # forced, e.g. while building reference_align/
            elif SEGMENTER == "auto" and model_ok and ref_ok:
                _ACTIVE = "align"
            elif SEGMENTER == "align" or (model_ok and os.path.exists(ref)):
                print("warning: phrase aligner not used (model missing or reference_align/ out of date) "
                      "- using energy dips", file=sys.stderr)
    return _ACTIVE


def segmenter_for_reference(ref_dir):
    """For the reference builders: the output folder decides the method, whatever SEGMENTER says.
    reference_align/ is cut by the aligner, any other folder (reference/) by energy dips. Without
    this, building reference/ with the aligner model present quietly used the aligner too."""
    global _ACTIVE
    _ACTIVE = "align" if "align" in os.path.basename(os.path.normpath(str(ref_dir))) else "energy"
    return _ACTIVE


ALIGN_MIN_CONFIDENCE = 0.3   # below this the aligner wasn't sure where the syllable is -> tone "unclear"
SR = 16000
HOP = 160            # 10 ms
WIN = 320            # 20 ms energy window
N_FFT = 512          # 32 ms STFT window
FMIN, FMAX = 50, 700   # 700: a higher voice's ngã/sắc rise goes past 400 Hz
NOISE_MS = 500       # leading silence used for the noise floor
MIN_RUN = 3          # min consecutive speech frames
MAX_GAP = 6          # merge gaps <= 60 ms (6 hops)
ALPHA = 10.0         # threshold scale - tune on annotated calibration data
MIN_ENERGY = 1e-6    # absolute floor so near-digital-silence doesn't break T_d
MIN_SYLL = 8         # min syllable length when splitting a phrase (80 ms)
SMOOTH = 5           # energy smoothing for boundary search (50 ms)


# ---------- 1. Pre-processing ----------
def load(path):
    y, _ = librosa.load(path, sr=SR)          # resample + anti-alias filter
    return librosa.util.normalize(y)          # peak = 1 (silence is in same file)


# ---------- 2. Segmentation (short-time energy) ----------
def _energy(y):
    frames = librosa.util.frame(y, frame_length=WIN, hop_length=HOP)
    return np.sum(frames ** 2, axis=0)


def _speech_runs(energy):
    """Runs of speech frames, short gaps merged: ([[start, end], ...], speech mask)."""
    n_noise = (int(NOISE_MS / 1000 * SR) - WIN) // HOP + 1
    e_noise = np.median(energy[:n_noise])
    # If the first 500 ms already contains speech, it is not a noise floor.
    # Fall back to the quietest 10% of frames (the pauses), and say so.
    # Clean recordings with real leading silence are unaffected.
    e_quiet = np.percentile(energy, 10)
    if e_noise > ALPHA * e_quiet:
        print("warning: first 500 ms is not silent - using quietest frames as noise floor",
              file=sys.stderr)
        e_noise = e_quiet
    thresh = max(ALPHA * e_noise, MIN_ENERGY)
    speech = energy > thresh

    runs, i = [], 0
    while i < len(speech):
        if speech[i]:
            j = i
            while j + 1 < len(speech) and speech[j + 1]:
                j += 1
            if j - i + 1 >= MIN_RUN:
                runs.append([i, j])
            i = j + 1
        else:
            i += 1
    if not runs:
        raise ValueError("No speech found - check ALPHA or recording.")

    # merge short gaps (glottalisation in nga / nang)
    merged = [runs[0]]
    for s, e in runs[1:]:
        if s - merged[-1][1] - 1 <= MAX_GAP:
            merged[-1][1] = e
        else:
            merged.append([s, e])
    return merged, speech


def _cut(y, s, e):
    """Frame indices [s, e] -> (samples, t0, t1)."""
    start, end = s * HOP, e * HOP + WIN
    return y[start:end], start / SR, end / SR


def segment(y):
    """Single syllable: the longest speech run (used for calibration words)."""
    s, e = max(_speech_runs(_energy(y))[0], key=lambda r: r[1] - r[0])
    return _cut(y, s, e)


# Aligner boundaries are refined to the nearby dip in loudness: the model "fires" for a letter near
# the END of its sound, so its word starts run late. Tested on the native speaker's 171 multi-word
# takes (leave-one-out): false tone flags 4.6 % (energy dips) -> 2.1 % (aligner) -> 1.5 % (snapped).
SNAP_BEFORE_S = 0.12      # look this far before the aligner's boundary for a dip...
SNAP_AFTER_S = 0.04       # ...and this far after
SNAP_NO_DIP_SHIFT_S = 0.04   # no dip: move the boundary this much earlier


def snap_to_energy(y, cuts_s):
    """Move each aligner boundary to the deepest loudness dip near it (mostly before it)."""
    loge = np.log(_energy(y) + MIN_ENERGY)
    loge = np.convolve(loge, np.ones(SMOOTH) / SMOOTH, mode="same")
    frames_per_s = SR / HOP
    out = []
    for c in cuts_s:
        f = c * frames_per_s
        a = int(max(0, f - SNAP_BEFORE_S * frames_per_s))
        b = int(min(len(loge) - 1, f + SNAP_AFTER_S * frames_per_s))
        win = loge[a:b + 1]
        mins = [i for i in range(1, len(win) - 1) if win[i] <= win[i - 1] and win[i] <= win[i + 1]]
        out.append((a + min(mins, key=lambda i: win[i])) / frames_per_s if mins else c - SNAP_NO_DIP_SHIFT_S)
    return out


def segment_syllables(y, n_syll, cuts_s=None):
    """Phrase: split the speech region into n_syll syllables.

    Boundaries are the n_syll - 1 most prominent dips in smoothed log energy.
    A pause between words is a deep dip, so it is always picked first; in
    connected speech the dip at the consonant between syllables is used.
    Returns a list of (samples, t0, t1).
    """
    energy = _energy(y)
    runs, speech = _speech_runs(energy)
    s, e = runs[0][0], runs[-1][1]             # first to last speech frame
    if n_syll <= 1:
        return [segment(y)]

    loge = np.log(energy[s:e + 1] + MIN_ENERGY)
    loge = np.convolve(loge, np.ones(SMOOTH) / SMOOTH, mode="same")
    dips, props = find_peaks(-loge, distance=MIN_SYLL, prominence=0)
    # keep dips that leave room for a syllable either side
    ok = (dips >= MIN_SYLL) & (dips <= len(loge) - 1 - MIN_SYLL)
    dips, prom = dips[ok], props["prominences"][ok]
    cuts = sorted((dips[np.argsort(prom)[::-1][:n_syll - 1]] + s).tolist())
    if cuts_s is not None:
        # boundaries from forced alignment (seconds) -> energy frames; keep them only if they are
        # in order, inside the speech and leave room for each syllable
        aligned = [int(round(c * SR / HOP)) for c in cuts_s]
        frames = [s, *aligned, e]
        if len(aligned) == n_syll - 1 and all(b - a >= MIN_SYLL for a, b in zip(frames, frames[1:])):
            cuts = aligned
    bounds = [s, *cuts, e]

    # Fast connected speech may not dip between every syllable. Instead of
    # failing, halve the longest piece until the count matches, and flag it.
    n_forced = 0
    while len(bounds) - 1 < n_syll:
        i = int(np.argmax(np.diff(bounds)))
        bounds.insert(i + 1, (bounds[i] + bounds[i + 1]) // 2)
        n_forced += 1
    if n_forced:
        print(f"warning: {n_forced} syllable boundaries estimated (no energy dip)",
              file=sys.stderr)

    out = []
    for a, b in zip(bounds[:-1], bounds[1:]):
        # trim any pause at the edges so duration and voicing reflect the syllable only
        idx = np.flatnonzero(speech[a:b + 1])
        if idx.size:
            a, b = a + idx[0], a + idx[-1]
        out.append(_cut(y, a, b))
    return out


# ---------- 3. Pitch ----------
def pitch(seg):
    f0, voiced, vprob = librosa.pyin(
        seg, fmin=FMIN, fmax=FMAX, sr=SR,
        frame_length=1024,     # 64 ms: >= 3 periods at 50 Hz, fits short syllables
        hop_length=HOP, resolution=PITCH_RESOLUTION)
    return _fix_octaves(f0), vprob   # NaN = unvoiced (kept on purpose)


OCTAVE_JUMP = 9.0    # semitones from the segment median that counts as an octave error


def _fix_octaves(f0):
    """Fold pYIN octave errors (halving/doubling) back toward the segment median.

    A real tone moves a few semitones within a syllable; a frame 9+ st away from
    the median is almost always pYIN locking onto half or double the true F0
    (common on creaky ngã/nặng). Those frames are shifted by 12 st; anything
    still too far after folding is set to NaN. Unvoiced frames are untouched.
    """
    f0 = f0.copy()
    ok = ~np.isnan(f0)
    if ok.sum() < 3:
        return f0
    st = 12 * np.log2(f0[ok] / np.median(f0[ok]))
    st = np.where(st > OCTAVE_JUMP, st - 12, st)
    st = np.where(st < -OCTAVE_JUMP, st + 12, st)
    st[np.abs(st) > OCTAVE_JUMP] = np.nan
    f0[ok] = np.median(f0[ok]) * 2 ** (st / 12)
    return f0


def speaker_f0_avg(calib_paths):
    """Eq 12-13: mean of per-file mean F0 (NaNs ignored)."""
    means = [np.nanmean(pitch(segment(load(p))[0])[0]) for p in calib_paths]
    return float(np.mean(means))


def utterance_f0_avg(path, n_syll):
    """Mean voiced F0 across an utterance, or None when no pitch is measurable."""
    y = load(path)
    segments = segment_syllables(y, n_syll)
    voiced_f0 = []
    for seg, _, _ in segments:
        f0, _ = pitch(seg)
        voiced_f0.extend(f0[~np.isnan(f0)])
    if not voiced_f0:
        return None
    return float(np.mean(voiced_f0))


# ---------- 4. Voice quality ----------
def h1_h2(seg, f0):
    S = np.abs(librosa.stft(seg, n_fft=N_FFT, hop_length=HOP))
    n = min(S.shape[1], len(f0))               # align frame counts
    S, f0 = S[:, :n], f0[:n]
    freqs = librosa.fft_frequencies(sr=SR, n_fft=N_FFT)
    H = librosa.f0_harmonics(S, f0=np.nan_to_num(f0), freqs=freqs, harmonics=[1, 2])
    H_db = librosa.amplitude_to_db(H, ref=1.0, top_db=None)
    diff = H_db[0] - H_db[1]
    diff[np.isnan(f0)] = np.nan                # unvoiced -> undefined
    return diff


def hnr(seg):
    snd = parselmouth.Sound(seg, sampling_frequency=SR)
    h = snd.to_harmonicity_cc(time_step=HOP / SR, minimum_pitch=75).values[0]
    h[h == -200] = np.nan                      # Praat's unvoiced marker
    return h


# ---------- 5. Feature extraction + LLM summary ----------
def resample_contour(x, n_points=10):
    """Sample a normalised-time contour at fixed points (interp over voiced frames)."""
    t = np.linspace(0, 1, len(x))
    ok = ~np.isnan(x)
    if ok.sum() < 2:
        return [None] * n_points
    grid = np.linspace(0, 1, n_points)
    vals = np.round(np.interp(grid, t[ok], x[ok]), 2)
    # Don't invent pitch before the first or after the last voiced frame (np.interp would copy the
    # edge value across, drawing a flat line that was never said). Those points stay empty.
    first, last = t[ok][0], t[ok][-1]
    step = 1 / (n_points - 1)
    return [None if g < first - step / 2 or g > last + step / 2 else float(v) for g, v in zip(grid, vals)]


def features(seg, t0, t1, f0_avg):
    """Feature summary for one syllable."""
    f0, vprob = pitch(seg)
    st = 12 * np.log2(f0 / f0_avg)             # Eq 11 (NaN stays NaN)
    t_norm = np.linspace(0, 1, len(st))        # Eq 10

    h12 = h1_h2(seg, f0)
    hn = hnr(seg)
    unvoiced = np.isnan(f0)
    voiced_st = st[~unvoiced]

    return {
        "start_s": round(t0, 3),
        "duration_ms": round((t1 - t0) * 1000),
        "contour_semitones_10pt": resample_contour(st),
        "start_st": float(np.round(voiced_st[0], 2)) if voiced_st.size else None,
        "end_st": float(np.round(voiced_st[-1], 2)) if voiced_st.size else None,
        "min_st": float(np.round(np.nanmin(st), 2)) if voiced_st.size else None,
        "max_st": float(np.round(np.nanmax(st), 2)) if voiced_st.size else None,
        "min_position": float(np.round(t_norm[np.nanargmin(st)], 2)) if voiced_st.size else None,
        "unvoiced_fraction": float(np.round(unvoiced.mean(), 2)),
        "unvoiced_mid_syllable": bool(unvoiced[len(st) // 4: 3 * len(st) // 4].any()),
        "mean_h1_h2_db": float(np.round(np.nanmean(h12), 2)) if np.any(~np.isnan(h12)) else None,
        "mean_hnr_db": float(np.round(np.nanmean(hn), 2)) if np.any(~np.isnan(hn)) else None,
    }


def syllables_from_text(text):
    """Syllables of a Vietnamese sentence: space-separated tokens, punctuation
    stripped. 'Xin chào, bạn khỏe không?' -> ['xin', 'chào', 'bạn', 'khỏe', 'không']"""
    words = [w.strip(".,!?;:\"'()[]…-–—").lower() for w in text.split()]
    return [w for w in words if any(c.isalpha() for c in w)]


def voiced_onset(word):
    """True if the syllable starts with a voiced consonant: 'đắt' -> True, 'tá' -> False."""
    import unicodedata
    onset = ""
    for ch in unicodedata.normalize("NFC", word.lower()):
        if unicodedata.normalize("NFD", ch)[0] in "aăâeêioôơuưy":
            break
        onset += ch
    return onset in VOICED_ONSETS


def _rhyme_start(word, t0, t1, vowel_s):
    """Where the tone is measured from (s): just before the vowel when the consonant is voiced and
    the cut leaves a sensible rhyme; otherwise the syllable start t0."""
    if vowel_s is None or not voiced_onset(word):
        return t0
    r = vowel_s - RHYME_MARGIN_S
    if r <= t0 or t1 - r < RHYME_MIN_S or r - t0 > RHYME_MAX_CUT * (t1 - t0):
        return t0
    return r


def extract(path, f0_avg, n_syll=1, words=None):
    """List of per-syllable feature dicts, in spoken order.
    Pass words (from syllables_from_text) to label each syllable and set n_syll."""
    if words:
        n_syll = len(words)
    y = load(path)
    cuts_s, confidence, vowels = None, None, None
    if words and segmenter_in_use() == "align":
        try:
            from align import align_words
            aligned = align_words(path, words)
            if len(words) > 1:                # each later word starts a syllable
                cuts_s = snap_to_energy(y, [a["start_s"] for a in aligned[1:]])
                confidence = [a["confidence"] for a in aligned]
            vowels = [a["vowel_start_s"] if a["confidence"] >= ALIGN_MIN_CONFIDENCE else None
                      for a in aligned]
        except Exception as exc:                              # model missing, odd audio, ...
            print(f"warning: alignment failed ({exc}) - using energy dips", file=sys.stderr)
    out = []
    for i, (seg, t0, t1) in enumerate(segment_syllables(y, n_syll, cuts_s)):
        r = _rhyme_start(words[i], t0, t1, vowels[i]) if vowels and i < len(vowels) else t0
        f = features(seg[int(round((r - t0) * SR)):], r, t1, f0_avg)
        # length and start stay those of the whole syllable (nặng is judged on length)
        f["start_s"], f["duration_ms"] = round(t0, 3), round((t1 - t0) * 1000)
        if r > t0:
            f["rhyme_start_s"] = round(r, 3)
        out.append(f)
    if words:
        for w, f in zip(words, out):
            f["syllable"] = w
    if confidence:
        for c, f in zip(confidence, out):
            f["align_confidence"] = c
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("calib", nargs="+", help="12 calibration WAVs")
    ap.add_argument("--target", required=True, help="learner WAV to analyse")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--text", help="Vietnamese target text, e.g. 'xin chào'")
    g.add_argument("--syllables", type=int, help="number of syllables")
    a = ap.parse_args()

    words = syllables_from_text(a.text) if a.text else None
    f0_avg = speaker_f0_avg(a.calib)
    print(json.dumps({"f0_avg_hz": round(f0_avg, 1),
                      "syllables": extract(a.target, f0_avg, a.syllables or 1, words)},
                     ensure_ascii=False, indent=2))