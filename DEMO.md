# Final presentation demo (2-3 minutes)

Open **`http://localhost:5173/?list=final&survey=off`** - the normal address with the demo list preselected
and the research survey turned off (no `?dev`, so the developer options stay hidden).

## Before going on stage
- [ ] Start the backend about 5 minutes early so the models are loaded (the first attempt is slow otherwise).
- [ ] Test in the actual room with the actual microphone. If normal speech is rejected as "too much
      background noise", lower `MIN_SNR_DB` in `backend/audio_quality.py` (e.g. 10 -> 8) and restart.
- [ ] Do the **voice check** (ma, má, mà...) in the room before you present, so the app knows your voice.
- [ ] Have the **backup video** of this exact run open in another tab.
- [ ] Use only your own voice or a teammate's. Don't play the reference speaker's recordings
      (her consent covers research listening only) and don't take audience volunteers.

## The run
Five items, chosen for variety: a tone drill, a single word, a short and a longer phrase, and a full
sentence; five of the six tones (sắc, hỏi, huyền, ngang, ngã); greetings, food and everyday questions.
Use *Next* to skip an item if time is short.

1. **"tá" - tone drill (pitch check only, no internet or AI needed)**
   - Say it correctly: green tick.
   - Press *Try again* and say it flat, like "ta": red cross, and the pitch chart shows your line
     missing the shaded area.
   - Say: *"The pitch analysis measures the tone against a native speaker."*
2. **"Phở" - a single word with the dipping hỏi tone.** Say it well: shows a word everyone in the
   room knows passing.
3. **"Cảm ơn" - phrase with AI feedback**
   - Say one tone wrong on purpose (e.g. "cảm" flat).
   - While it loads: *"The pitch analysis measures; the AI explains it in plain English."*
   - Read the tip aloud.
4. **"Cà phê sữa đá" - four tones in one phrase.** Say it well: the four pitch charts side by side
   show how much each syllable moves.
5. **"Bây giờ là mấy giờ?" - a full sentence.** Shows it works on connected speech, not just
   single words.
6. **End screen** - the six-tone summary and trends.

## If something fails
Switch to the backup video without fuss: *"Here's a recording of the same run."*

## After the demo (one slide)
Show the native speaker whose "bằng" was marked wrong: the app compares against one reference
speaker, which leads into "more reference speakers" as future work.
