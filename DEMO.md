# Final presentation demo (2-3 minutes)

Open **`http://localhost:5173/?list=final`** - the normal address with the demo list preselected
(no `?dev`, so the developer options stay hidden).

## Before going on stage
- [ ] Start the backend about 5 minutes early so the models are loaded (the first attempt is slow otherwise).
- [ ] Test in the actual room with the actual microphone. If normal speech is rejected as "too much
      background noise", lower `MIN_SNR_DB` in `backend/audio_quality.py` (e.g. 10 -> 8) and restart.
- [ ] Do the **voice check** (ma, má, mà...) in the room before you present, so the app knows your voice.
- [ ] Have the **backup video** of this exact run open in another tab.
- [ ] Use only your own voice or a teammate's. Don't play the reference speaker's recordings
      (her consent covers research listening only) and don't take audience volunteers.

## The run
1. **"tá" (tone drill, pitch check only - no internet or AI needed)**
   - Say it correctly: green tick.
   - Press *Try again* and say it flat, like "ta": red cross, and the pitch chart shows your line
     missing the shaded area.
   - Say: *"The pitch analysis measures the tone against a native speaker."*
2. **"Cảm ơn" (phrase with AI feedback)**
   - Say one tone wrong on purpose (e.g. "cảm" flat).
   - While it loads: *"The pitch analysis measures; the AI explains it in plain English."*
   - Read the tip aloud.
3. **"Xin chào"** - say it well, so the audience sees a clean result.
4. **End screen** - the six-tone summary and trends.

## If something fails
Switch to the backup video without fuss: *"Here's a recording of the same run."*

## After the demo (one slide)
Show the native speaker whose "bằng" was marked wrong: the app compares against one reference
speaker, which leads into "more reference speakers" as future work.
