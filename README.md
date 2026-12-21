# Vietnamese Tutor

> **This is version 2 (the `v2` branch), in development.** Version 1.0 was built and studied during the UWA x VinUni
> New Colombo Plan (NCP) Mobility Program and is kept unchanged on `main` and the [`v1.0` tag](../../tree/v1.0).
> Version 2 continues the project beyond the program and builds on version 1.0. The app, pipeline and tools
> described below are shared by both versions; what has changed is in
> [What is new in version 2](#4-what-is-new-in-version-2), and the version 1.0 study is in
> [section 7](#7-the-version-10-study).

**Investigating the Usefulness of Large Language Models in Giving Tonal Feedback for Foreign Speakers Learning Vietnamese as a Second Language**

A web app where learners of Vietnamese record a word or phrase and get plain-English feedback on their
tones and pronunciation. Code measures the errors; a large language model (LLM) explains them. Version 1.0 was
built as the research instrument for a University of Western Australia (UWA) study-tour project. Version 2
aims to extend it with more phrases, more reference speakers and a clearer course structure.

**Team:** version 1.0: Lucas Koh, Victoria Mok, Tahli Hodgson; version 2: Lucas Koh, Victoria Mok.
**Supervisors:** Jin Hong and Prof Thanh Nguyen Ha.

---

## Contents

1. [Background and research question](#1-background-and-research-question)
2. [What the app does](#2-what-the-app-does)
3. [How the pipeline works](#3-how-the-pipeline-works)
4. [What is new in version 2](#4-what-is-new-in-version-2)
5. [Roadmap](#5-roadmap)
6. [Getting and developing version 2](#6-getting-and-developing-version-2)
7. [The version 1.0 study](#7-the-version-10-study)
8. [Repository layout](#8-repository-layout)
9. [Running the app](#9-running-the-app)
10. [Data, privacy and licensing](#10-data-privacy-and-licensing)
11. [Testing and evaluation tools](#11-testing-and-evaluation-tools)
12. [References](#12-references)

---

## 1. Background and research question

Vietnam's economic growth since the 1986 Đổi Mới reforms has brought rising foreign investment [1, 2] and
more foreign workers [3, 4], with growth expected to continue [5], and with them growing demand for Vietnamese as a second language (VSL) [6].
Research on VSL learning is still limited, but tones stand out as the hardest part: in a study of 60
foreign learners, 36 reported tones as a difficulty [6], and tones are especially hard for speakers of
non-tonal languages such as English [7].

Existing tools such as StudyIntonation overlay a learner's pitch contour on a native speaker's, but pitch
curves and similarity scores alone may not help learners fix their errors [8]. In English, learners who
received GPT-generated feedback alongside visual feedback improved their prosody and intelligibility [9].

**Research question:** *Can LLMs give useful tonal feedback to learners of Vietnamese?*

## 2. What the app does

The app targets **Northern Vietnamese** (not only the Hà Nội accent) and scores learners against a native Northern reference speaker. A session runs like this:

1. **Background survey** (research mode): first language, tonal-language experience, time spent learning Vietnamese.
2. **Voice check:** the learner records the six tones of *ma* (ma, má, mà, mả, mã, mạ). This gives their
   average pitch, pitch range and level-tone length, so their voice can be compared fairly with a native speaker's.
3. **Practice:** for each of the 16 items in a list (tones on one syllable, then words and phrases from easy
   to hard), the learner records themselves and gets:
   - a short summary and per-word feedback in plain English, with a practice tip;
   - a chart of their pitch against the native speaker's, with a "close enough" band;
   - vocal tract diagrams (tongue and lip positions) for the hardest vowels and consonants;
   - the native speaker's recording, when the feedback suggests listening to it (see [section 10](#10-data-privacy-and-licensing) on consent);
   - a short survey on the feedback (research mode).
4. **End of session:** a summary of how many of the six tones were said correctly and which errors and
   tone trends came up most, plus the final survey.

Recordings that are too quiet, distorted or noisy are rejected with a "record again" message before any
analysis.

## 3. How the pipeline works

```text
                      ┌─ Transcription phase ─────────────────────────────┐
                      │ PhoWhisper ASR → word-by-word comparison with the │
 learner's recording ─┤ target text → JSON of differences                 ├─→ LLM (Claude) → plain-English
  (+ voice check)     │                                                   │    feedback, shown with the
                      ├─ DSP phase ───────────────────────────────────────┤    pitch chart and diagrams
                      │ forced alignment → pYIN pitch → compare with the  │
                      │ native reference → right / wrong / unclear (JSON) │
                      └───────────────────────────────────────────────────┘
```

The two phases run **in parallel**, then their outputs go to the LLM.

**Transcription phase** (`backend/transcribe.py`, `backend/feedback.py`)
- PhoWhisper [10] transcribes the recording, with a confidence score per word.
- The transcript is aligned to the target text word by word (edit distance, so one missed word doesn't
  shift the rest), and each difference is classified as tone, vowel, initial consonant or final consonant.
- Northern-dialect spellings that sound the same (d / gi / r, for example) are not errors, and low-confidence
  or commonly confused sounds are reported as "unclear" rather than wrong.
- This phase is **skipped for single-syllable tone drills**, where ASR is unreliable.

**DSP phase** (`backend/tone_features.py`, `align.py`, `compare.py`)
- The audio is resampled to 16 kHz and normalised, then split into syllables by a **forced aligner**
  (wav2vec2 CTC, refined to nearby dips in loudness).
- Pitch is tracked with **pYIN** [11] and converted to semitones relative to the learner's average pitch
  from the voice check. Each syllable becomes a 10-point contour, measured from the vowel when the syllable
  starts with a voiced consonant.
- Each contour is compared with the native reference for that syllable, point by point, inside a tolerance
  band. Small timing shifts, consonant onsets and a final sag are forgiven; a tone going the wrong way is not.
- Each syllable is labelled **right**, **wrong** or **unclear** (pitch could not be measured reliably). A
  closest-of-six-tones check then separates easily confused "sister" tones.
- The reference is one native Northern speaker saying 100 phrases three times. Contours are averaged across
  takes, and noisy takes are left out automatically (`backend/reference_align/`).

**LLM phase** (`backend/feedback.py`)
- The LLM (Claude Sonnet 5.5 [12], through the Anthropic API) receives the target, the transcript and the
  detected differences. The pitch evidence is converted to plain English first; no raw numbers are sent.
- **The LLM does not detect errors.** It only explains what the code found, in encouraging plain English,
  and decides whether to suggest listening to the native speaker. It reports at most two items per attempt.
  This keeps feedback grounded in measurements rather than the model's own judgement.
- If nothing is wrong, or the LLM call fails, feedback is written by plain code instead (`feedback_source`
  records which).

## 4. What is new in version 2

Version 2 is not part of the submitted program work. It keeps the same two-phase pipeline as version 1.0.
So far it adds fixes from the study feedback,
tools for adding more reference speakers, and an early preview of the new course.

### Fixes from the study feedback

- A learner's "u" for a target "o" or "ô" is treated as a likely mishearing, not an error (with a test).
- Feedback reports at most two items and a shorter summary, because participants found feedback on long
  phrases too wordy.
- An unclear tone check now says the word is not marked right or wrong, and how to try again.
- The survey question comparing the app with a teacher is required, with an "I haven't had the teacher's
  feedback" answer.

These changes are covered by unit tests (for example `test_leniency.py`) but have not yet been checked on
new learner recordings.

### Other changes

- **Native-speaker demo notice:** after **Begin** on "Demo 1: Native speaker", a screen explains the
  project in plain Vietnamese (with an English toggle) before the voice check.
- **Developer survey switch:** with `?dev`, a checkbox on the start screen turns the research survey off
  for that session.
- **Reference-speaker recording page** (developer only): start the API with `ENABLE_REFERENCE_RECORDING=1`
  and use the link on the `?dev` start screen (or open `?dev&record_reference`). A new speaker first fills
  in and signs a form (name in Vietnamese, date of birth, gender, country of residence, home city, home
  province, dialect spoken, consent and a drawn signature); then they record the 100 phrases one at a time
  with playback and redo. Everything is saved outside the repo in `reference-recordings/<speaker>/`:
  `registration.json` and `signature.png` (a signed form is never overwritten) and the clips in the
  `split_100.m` layout (`round<N>/001.wav ...`), so
  `python3 build_reference.py --clips ../../reference-recordings/<speaker>` works unchanged. The consent
  wording (`backend/speaker_options.py`, `CONSENT_VERSION`) is a draft until it has been
  checked, and the recordings must stay on this machine or other storage the team controls. It names only
  the Vietnamese Tutor team, not a university, because the project may continue outside UWA.
  Speakers who sign this form agree that their recordings may be played to learners in the app. The
  original reference speaker's consent covers research listening only, and `NATIVE_AUDIO_PLAYBACK` stays
  off by default and applies to the whole app, so keep it off unless every speaker whose clips can play
  has agreed.
- **v2 preview (`?v2`):** add `?v2` to the address (for example `http://localhost:5173/?v2`), or use
  **Preview the new version (v2)** on the v1 start screen. The preview is one-way: it has no link back to
  v1 and does not change how v1 works.
  - A chapter menu: **Northern** (the main chapter), **Southern** (early preview, aimed at learners
    travelling to Sài Gòn; only Northern pronunciation is scored) and **Central** (planned).
  - An intro page for each chapter, with a stub lesson button for every v2 phrase category.
  - An **accent guide** (`?v2=dialects`): a map of Vietnam with an optional view of the smaller groups, how
    the accents differ (tones, sounds, everyday words), and a note that accents change gradually and have no
    exact borders.
  - An **About page** (`?v2=about`). Its text is a generated placeholder, marked as one on the page, and
    must be replaced with properly written, approved text before release.
  - An **EN | TV | CN** language toggle. CN is shown but disabled: Chinese text is planned for version 3.
    The Vietnamese text is a draft and has not been checked by a native speaker.
  - Deep links: `?v2=north`, `?v2=south`, `?v2=dialects`, `?v2=about`.
  - To switch a lesson on, set `enabled: true` and add an `href` for it in `frontend/src/v2/chapters.ts`.
    All lessons are off. The code is in `frontend/src/v2/`.
  - Scope: the **Northern** chapter means Northern Vietnamese in general, not only the Hà Nội accent.
- **Draft phrase list:** [`docs/v2-phrases.md`](docs/v2-phrases.md) lists 642 phrases in 24 categories for
  the new lessons. It has not been checked by a native speaker yet, and nothing in it is switched on.

## 5. Roadmap

### Planned for version 2

1. **More native reference speakers.** Accept a tone if it matches any of several Northern speakers, so
   natural variation (for example hỏi with or without a final rise) isn't marked wrong, and so "matches this
   speaker" can be told apart from "matches Northern". The speakers' clips must be added to the reference set
   and their audio kept on storage the team controls.
2. **Fewer "unclear" results**, especially for short and glottalised tones (sắc, nặng). The first step is to
   find out why syllables come back unclear (tone type, segmentation or recording quality), then fix the
   biggest cause and tune it on labelled learner recordings (see the known limitation in
   `test_compare_audio_reference.py`).
3. **Teacher comparison:** learner recordings labelled by native teachers, to measure how often the app agrees.
4. **The full phrase list**, recorded by native speakers after a native check of the text. Lessons are
   switched on one group at a time in `frontend/src/v2/chapters.ts`.
5. **Speed on different devices:** measure where the time goes for each attempt and compare alternative
   recognisers and aligners on the same recordings before changing any.
6. **Comparing LLMs** for feedback quality (the model picker in `?dev` already allows this).
7. **An exploratory group of heritage speakers** (learners with Vietnamese family backgrounds), subject to
   ethics approval. Survey questions would ask about family origin and generation, which words and which
   pronunciation they use at home, and their own rating of their Vietnamese. Results would be reported per
   speaker and descriptively, to inform a possible heritage path later.

### Later (version 3 or beyond)

- **Scoring Southern pronunciation**, which needs its own reference set (hỏi and ngã merge in many Southern
  accents, giving five tones).
- **Chinese text** and the CN option in the language toggle.
- **A heritage-learner path** through the course, based on what the exploratory group shows.
- **Consonant differences between accents** (such as d, gi, v and r), which the pitch check does not see.
- **A longitudinal study:** after 25 hours of learning, a native teacher rates all learners; half then use
  the app for 25 more hours; the same teacher, blind to group, rates everyone again.
- **Learners with other first languages**, including tonal languages such as Mandarin, Thai or Cantonese.

## 6. Getting and developing version 2

### Getting version 2

New copy of the project:
```bash
git clone https://github.com/vtoriam/vietnamese-tutor.git
cd vietnamese-tutor
git switch v2
```

Existing copy:
```bash
cd vietnamese-tutor
git fetch origin
git switch v2          # first time: sets up the local v2 branch from origin/v2
git pull
```

Check which version you are on with `git branch --show-current` (`v2`) or `git describe --tags`
(`v1.0` means you are exactly on the submitted version). Then set up and run the app as in
[section 9](#9-running-the-app).

### Workflow

```bash
git switch v2 && git pull                 # start from the latest version 2
git switch -c feat/<name>                 # one branch per change
# ...commit...
git push -u origin feat/<name>            # then open a pull request into v2 (not main)
```

- Pull requests go into **`v2`**. Merge `v2` into `main` only when releasing version 2, then tag it (`v2.0`).
- To look at or run version 1.0: `git switch --detach v1.0` (and `git switch v2` to come back).
- The setup and run commands in [section 9](#9-running-the-app) are the same for version 2.

## 7. The version 1.0 study

This is the study run with version 1.0 during the NCP program. Version 2 has not been studied yet.

### The study

- **Participants:** 5 UWA students. Four spoke English as their first language and one spoke Cantonese (a
  tonal language). Four had been learning Vietnamese for under six months, one for 1–2 years.
- **Procedure:** a background survey, the voice check, then the 16 words and phrases of **list A**. After
  each item, participants rated how helpful the feedback was, whether they understood it, and whether the app
  judged them correctly. A final survey rated clarity, trust, likelihood of using the app and the most useful
  feature.
- **Ratings** were on a 1–5 scale, recorded under an anonymous session ID.

### Results

Five participants completed the final survey; four also rated individual items (63 item ratings).

**Overall ratings (1–5):**

| Measure | n | Mean | Range |
|---|---|---|---|
| Feedback was clear | 5 | 4.4 | 4–5 |
| Feedback helped improve tones | 5 | 4.0 | 3–5 |
| Trusted the feedback was correct | 5 | 3.8 | 2–5 |
| Would use the app | 4 | 3.75 | 3–5 |

- Four of five participants chose **the native audio** as the most useful feature; one chose the written feedback.
- **Per item:** mean helpfulness 4.29 / 5. Participants understood the feedback for 75% of items (partly 17%,
  not 8%) and thought the app judged them correctly for 78% (incorrectly 13%, unsure 10%).
- **Unclear tone checks:** 38 of 135 syllables (28%) were unclear. Items with an unclear syllable were rated
  lower (3.88 vs 4.54), and 6 of the 8 "judged incorrectly" responses were on such items. Unclear labels were
  most common for sắc (12 of 28) and nặng (8 of 22); ngang was most reliable (24 of 31 right, 6 unclear).
- **Comments:** correct tones sometimes marked wrong and vowels confused ("u" for "ô"); short, glottalised
  tones (especially nặng) and duration handled poorly; feedback on long phrases too wordy; and confusion when
  a tone could not be assessed.

### Discussion and limitations

Participants found the feedback **clear and helpful but were less sure it was correct**. This matches earlier
work: LLM feedback alongside visual feedback helps [9], while pitch curves alone are not enough [8]. Because
the LLM only explains what the code detects, **feedback can only be as good as the detection**, and the main
weakness was the high share of unclear results, possibly due to short and glottalised tones and syllable
segmentation (not tested).

**Limitations**
- Small sample (5 learners, one session), a single dialect, and mostly beginners, who may not yet be able to
  judge whether the app assessed them correctly.
- **One female reference speaker.** "Correct" means sounding like one person. Northern speakers vary,
  especially in hỏi (a full dip vs a slight rise at the end [13]), so natural variants can be marked wrong.
  In informal testing, other native speakers were sometimes marked wrong, and some felt the reference
  "did not sound natural".
- Pitch tracking is less reliable for the creaky tones; hỏi was often heard as huyền, and ngã as nặng or sắc.

## 8. Repository layout

```text
backend/            FastAPI server and the analysis pipeline (Python)
  api.py              sessions, attempts, voice check, survey; runs the two phases in parallel
  transcribe.py       PhoWhisper transcription with per-word confidence
  feedback.py         word alignment, difference classification, leniency rules, LLM call, fallback feedback
  sound_hints.py      common English-speaker errors and how to fix them
  tone_features.py    loading, segmentation, pYIN pitch, contours
  align.py            forced aligner (wav2vec2 CTC with Viterbi alignment)
  compare.py          contour comparison and right / wrong / unclear verdicts
  calibration.py      voice check: average pitch, range, level-tone length
  audio_quality.py    rejects quiet, clipped or noisy recordings
  reference_recording.py, speaker_options.py   reference-speaker registration and recording (developer only)
  build_reference.py, compile_reference.py   build the native reference from the clips
  reference/, reference_align/                compiled native reference (energy-dip and aligned versions)
  loo_eval.py         native false-flag rate (leave-one-out)
  test_*.py           unit and pipeline tests
frontend/           React + Vite + TypeScript app (recorder, results, pitch charts, survey, summary)
  src/data/           practice lists (A, B, practice, demo sets) and survey questions
  src/v2/             the version 2 preview (chapter menu, intro pages, accent guide, About page)
contract/           openapi.yaml, the API contract between frontend and backend
docs/               design notes (design-summary.md is the original version 1 design) and the draft version 2 phrase list
DEMO.md             run sheet for the final presentation demo
```

## 9. Running the app

You need Python 3.11, Node.js, ffmpeg and an Anthropic API key. Full details are in
[backend/README.md](./backend/README.md) and [frontend/README.md](./frontend/README.md).

**Backend**
```bash
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python3 download_aligner.py                 # forced aligner model (optional; falls back to energy dips)
echo "ANTHROPIC_API_KEY=sk-..." > .env
uvicorn api:app --host 0.0.0.0 --port 8000
```

**Frontend**
```bash
cd frontend
npm install
npm run dev                                 # http://localhost:5173
```
Set `VITE_USE_MOCKS=true` to try the interface without the backend.

**Useful addresses**

| Address | What it opens |
|---|---|
| `localhost:5173` | the study app (lists A, B and Practice) |
| `?list=A`, `?list=B`, `?list=practice` | preselects a list (for study links) |
| `?list=final` | the 5-item presentation demo (see [DEMO.md](./DEMO.md)) |
| `?dev` | developer mode: demo sets and the feedback-model picker |
| `?survey=off` | turns the research survey off for demos and testing |

**Main backend settings** (environment variables; the full table is in [backend/README.md](./backend/README.md))

| Setting | Default | Purpose |
|---|---|---|
| `LLM_MODEL` | `claude-sonnet-5-5` | model that writes the feedback |
| `SEGMENTER` | `auto` | use the forced aligner when its model and matching reference are present |
| `ASR_DEVICE` | `auto` | run PhoWhisper on an NVIDIA or Apple GPU if available, else CPU |
| `NATIVE_AUDIO_PLAYBACK` | off | let learners hear the native reference recordings (consent required) |
| `SKIP_WARM_UP` | off | `1` starts the API without loading PhoWhisper (no Hugging Face login needed); learner feedback won't work, but the reference-speaker recording page does |
| `ENABLE_REFERENCE_RECORDING` | off | `1` turns on the developer-only reference-speaker recording endpoints |
| `SURVEY_DIR` | `../../survey-responses` | where survey answers are saved, outside the repository |

## 10. Data, privacy and licensing

- **No participant audio is stored or committed.** Recordings are deleted after analysis.
  `SAVE_DEBUG_AUDIO` is for developer testing only.
- **Survey answers** are saved by anonymous session ID to `survey-responses/` *next to* the repository,
  never inside it.
- **The native reference speaker is anonymous.** Their recordings were made for research analysis, so
  playback to learners is **off by default** (`NATIVE_AUDIO_PLAYBACK=1` only with the speaker's written agreement).
- Never commit audio recordings, `.env` files or model weights.
- **Licences:** the code is MIT-licensed (see [LICENSE](./LICENSE)). The forced-aligner model
  (`nguyenvulebinh/wav2vec2-base-vietnamese-250h`) is **CC BY-NC 4.0, research use only**, so any commercial
  use would need a different aligner. Check the licences of PhoWhisper and other dependencies before reuse.

### Before anything is made public or commercial

- The forced-aligner model is **CC BY-NC 4.0 (research use only)**; a commercial version needs another aligner.
- Recordings in `backend/Audio/` and the native reference must stay within what each speaker consented to.

## 11. Testing and evaluation tools

```bash
cd backend
python3 -m unittest discover -p "test_*.py"     # unit and pipeline tests
python3 loo_eval.py reference_align              # leave-one-out check on the native speaker's own takes
```

On the native speaker's own recordings (each take checked against the other two), the aligned pipeline wrongly
fails **1.7% of syllables** (3.9% of phrases), compared with 5.2% (10.0%) when cutting syllables by energy
dips alone. These figures use one speaker; they measure consistency, not accuracy for learners.

## 12. References

[1] OECD, "FDI Qualities Review of Viet Nam: Powering the Next Growth Phase," OECD Publishing, Paris, 2026. https://doi.org/10.1787/a3c78dac-en

[2] World Bank Group, "Foreign direct investment, net inflows (BoP, current US$) - Viet Nam." https://data.worldbank.org/indicator/BX.KLT.DINV.CD.WD?end=2024&locations=VN&start=1987

[3] H. M. Kim, "Foreign direct investment and urban growth in Vietnam: spatial, economic, and demographic perspectives," *Asian Geographer*, vol. 41, no. 2, pp. 167–184, 2024. doi: 10.1080/10225706.2023.2244946

[4] T. Dung, "Viet Nam becomes more attractive to foreign workers." https://en.baochinhphu.vn/viet-nam-becomes-more-attractive-to-foreign-workers-111240502154651576.htm

[5] International Monetary Fund, "Real GDP growth." https://www.imf.org/external/datamapper/NGDP_RPCH@WEO/OEMDC/ADVEC/WEOWORLD

[6] T. N. A. Nguyen and T. K. T. Nguyen, "A study on common language problems encountered by foreign learners in learning Vietnamese at The University of Danang - University of Foreign Language Studies," *Tạp chí Khoa học và Công nghệ*, vol. 23, no. 6B, 2025. doi: 10.31130/ud-jst.2025.23(6B).193

[7] H. T. Nguyen and M. A. Macken, "Factors Affecting the Production of Vietnamese Tones: A Study of American Learners," *Studies in Second Language Acquisition*, vol. 30, no. 1, pp. 49–77, 2008. doi: 10.1017/S0272263108080030

[8] L. Vu Duc, H. Cao Van, L. Nguyen Phuoc, and Q. Nguyen Viet, "Analysis of Vietnamese tones to optimize database in speech synthesis using unit selection method," in *Proc. IEEE ISSPIT*, 2012, pp. 43–48. doi: 10.1109/ISSPIT.2012.6621258

[9] K. Hirschi, O. Kang, M. Yang, J. H. L. Hansen, and K. Beloin, "Artificial Intelligence-Generated Feedback for Second Language Intelligibility: An Exploratory Intervention Study on Effects and Perceptions," *Language Learning*, vol. 75, no. S1, pp. 204–241, 2025. doi: 10.1111/lang.12719

[10] T.-T. Le, L. T. Nguyen, and D. Q. Nguyen, "PhoWhisper: Automatic speech recognition for Vietnamese," arXiv:2406.02555, 2024.

[11] M. Mauch and S. Dixon, "pYIN: A fundamental frequency estimator using probabilistic threshold distributions," in *Proc. IEEE ICASSP*, 2014, pp. 659–663. doi: 10.1109/ICASSP.2014.6853678

[12] Anthropic, "System Card: Sonnet 5.5," September 2026.

[13] V. L. Nguyen and J. A. Edmondson, "Tones and voice quality in modern northern Vietnamese: Instrumental case studies," *Mon-Khmer Studies*, vol. 28, pp. 1–18, 1998. http://purl.org/sealang/nguy1998tones.pdf
