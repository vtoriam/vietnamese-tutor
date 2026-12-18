import { Mic, Square } from "lucide-react";
import { useState } from "react";
import { ApiError, isSpeakerRegistered, listReferencePhrases, saveReferenceClip, type ReferencePhrase } from "@/api/client";
import { SpeakerForm } from "@/components/SpeakerForm";
import { Button } from "@/components/ui/button";
import { useRecorder } from "@/hooks/useRecorder";

// Developer-only page (?dev&record_reference) for recording native reference speakers.
// Needs the API started with ENABLE_REFERENCE_RECORDING=1. A new speaker first fills in and signs the
// registration form; clips are then saved outside the repo, in the layout build_reference.py reads
// (<speaker>/round<N>/001.wav ...).

const MAX_PHRASE_MS = 8_000; // a little longer than the learner limit: reference speakers read slowly and clearly

export function ReferenceRecordingPage() {
  const recorder = useRecorder(MAX_PHRASE_MS);
  const [speaker, setSpeaker] = useState("");
  const [round, setRound] = useState("round1");
  const [needsForm, setNeedsForm] = useState(false);
  const [phrases, setPhrases] = useState<ReferencePhrase[] | null>(null);
  const [index, setIndex] = useState(0);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState<string | null>(null);

  const speakerValid = /^[a-z0-9][a-z0-9_-]{0,31}$/.test(speaker);
  const phrase = phrases?.[index];
  const isRecording = recorder.status === "recording";
  const isRecorded = recorder.status === "recorded";
  const doneCount = phrases?.filter((item) => item.recorded).length ?? 0;

  const goTo = (next: number) => {
    recorder.reset();
    setMessage(null);
    setIndex(next);
  };

  const handleStart = async () => {
    setMessage(null);
    try {
      if (await isSpeakerRegistered(speaker)) {
        await handleLoad();
      } else {
        setNeedsForm(true);
      }
    } catch (error) {
      // A 404 here means the API that answered is an older copy without the registration routes.
      setMessage(
        error instanceof ApiError && error.status === 404
          ? "The API doesn't have the registration routes. Stop it and start it again from this branch with ENABLE_REFERENCE_RECORDING=1."
          : error instanceof Error ? error.message : String(error),
      );
    }
  };

  const handleLoad = async () => {
    setMessage(null);
    try {
      const loaded = await listReferencePhrases(speaker, round);
      setPhrases(loaded);
      const firstMissing = loaded.findIndex((item) => !item.recorded);
      setIndex(firstMissing === -1 ? 0 : firstMissing);
    } catch (error) {
      setMessage(error instanceof Error ? error.message : String(error));
    }
  };

  const handleSave = async () => {
    if (!phrase || !recorder.audioBlob || !phrases) {
      return;
    }
    setSaving(true);
    setMessage(null);
    try {
      await saveReferenceClip(speaker, round, phrase.num, recorder.audioBlob);
      setPhrases(phrases.map((item) => (item.num === phrase.num ? { ...item, recorded: true } : item)));
      recorder.reset();
      if (index < phrases.length - 1) {
        setIndex(index + 1);
      } else {
        setMessage("That was the last phrase in this round.");
      }
    } catch (error) {
      setMessage(error instanceof Error ? error.message : String(error));
    } finally {
      setSaving(false);
    }
  };

  if (needsForm && !phrases) {
    return (
      <SpeakerForm
        speaker={speaker}
        onDone={() => {
          setNeedsForm(false);
          void handleLoad();
        }}
      />
    );
  }

  if (!phrases || !phrase) {
    return (
      <main className="stage-one">
        <section className="survey-card" aria-labelledby="reference-heading">
          <h2 id="reference-heading">Record a reference speaker</h2>
          <p className="survey-intro">
            Developer only. A new speaker fills in and signs a form first. Recordings and the form are saved
            outside the repo, in the reference-recordings folder.
          </p>
          <label className="survey-question">
            <span className="field-label">Speaker id (lowercase letters, digits, - or _)</span>
            <input
              type="text"
              value={speaker}
              maxLength={32}
              onChange={(event) => setSpeaker(event.target.value.trim())}
              placeholder="e.g. speaker1"
            />
          </label>
          <label className="survey-question">
            <span className="field-label">Round</span>
            <select value={round} onChange={(event) => setRound(event.target.value)}>
              {[1, 2, 3, 4, 5].map((n) => (
                <option key={n} value={`round${n}`}>{`round${n}`}</option>
              ))}
            </select>
          </label>
          {message ? <p className="survey-error" role="alert">{message}</p> : null}
          <Button type="button" className="survey-submit" onClick={handleStart} disabled={!speakerValid}>
            Start
          </Button>
        </section>
      </main>
    );
  }

  return (
    <main className="stage-one">
      <section className="survey-card">
        <p className="survey-intro">
          {speaker} · {round} · {doneCount} of {phrases.length} recorded
        </p>
        <h2>
          {phrase.num}. {phrase.text}
        </h2>
        <p>{phrase.recorded ? "Already recorded: saving again replaces it." : "Not recorded yet."}</p>

        <section className="recorder-card" aria-label="Reference recorder">
          <Button
            type="button"
            className={`record-button ${isRecording ? "record-button-stop" : ""}`}
            onClick={isRecording ? recorder.stop : recorder.start}
            aria-label={isRecording ? "Stop recording" : "Start recording"}
            disabled={saving}
          >
            {isRecording ? <Square /> : <Mic />}
          </Button>
          <p className="record-label">{isRecording ? "Tap to stop" : "Tap to record"}</p>
          {recorder.error ? <p role="alert">Recording failed ({recorder.error}). Try again.</p> : null}
          {isRecorded && recorder.audioUrl ? (
            <div className="recorded-controls">
              <audio controls src={recorder.audioUrl} aria-label="Playback" />
              <div className="recorder-actions">
                <Button type="button" variant="outline" onClick={recorder.reset} disabled={saving}>
                  Redo
                </Button>
                <Button type="button" onClick={handleSave} disabled={saving}>
                  {saving ? "Saving..." : "Save and next"}
                </Button>
              </div>
            </div>
          ) : null}
        </section>

        {message ? <p role="alert">{message}</p> : null}

        <div className="recorder-actions">
          <Button type="button" variant="outline" onClick={() => goTo(index - 1)} disabled={index === 0 || isRecording}>
            Back
          </Button>
          <Button type="button" variant="outline" onClick={() => goTo(index + 1)} disabled={index === phrases.length - 1 || isRecording}>
            Skip
          </Button>
        </div>
      </section>
    </main>
  );
}
