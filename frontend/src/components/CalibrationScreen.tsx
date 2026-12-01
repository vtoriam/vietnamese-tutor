import { AlertCircle, AlertTriangle, CheckCircle2 } from "lucide-react";
import { useState } from "react";
import { ApiError, calibrateSession, type Calibration } from "@/api/client";
import { PromptCard, type Prompt } from "@/components/PromptCard";
import { Recorder } from "@/components/Recorder";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Progress, ProgressLabel, ProgressValue } from "@/components/ui/progress";

// The six tones on one syllable, in the order the backend expects.
const CALIBRATION_WORDS: Prompt[] = [
  { id: "calib_ma", vietnamese: "ma", english: "ghost", unit: "word" },
  { id: "calib_ma_sac", vietnamese: "má", english: "cheek", unit: "word" },
  { id: "calib_ma_huyen", vietnamese: "mà", english: "but", unit: "word" },
  { id: "calib_ma_hoi", vietnamese: "mả", english: "grave", unit: "word" },
  { id: "calib_ma_nga", vietnamese: "mã", english: "code", unit: "word" },
  { id: "calib_ma_nang", vietnamese: "mạ", english: "rice seedling", unit: "word" },
];

type CalibrationScreenProps = {
  sessionId: string;
  onDone: (calibration: Calibration | null) => void;
};

type Phase = "recording" | "checking" | "done" | "failed";

export function CalibrationScreen({ sessionId, onDone }: CalibrationScreenProps) {
  const [index, setIndex] = useState(0);
  const [recordings, setRecordings] = useState<Blob[]>([]);
  const [phase, setPhase] = useState<Phase>("recording");
  const [result, setResult] = useState<Calibration | null>(null);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [confirmingSkip, setConfirmingSkip] = useState(false);
  const word = CALIBRATION_WORDS[index];

  const submit = async (all: Blob[]) => {
    setPhase("checking");
    try {
      const calibration = await calibrateSession(sessionId, all);
      setResult(calibration);
      setPhase("done");
    } catch (error) {
      if (error instanceof ApiError) {
        // CALIBRATION_FAILED already explains which words to redo; show anything else with its status.
        setErrorMessage(
          error.code === "CALIBRATION_FAILED"
            ? error.message
            : `The server returned an error (${error.status}): ${error.message}` +
                (error.status === 404 ? " The backend may be an old version; restart it." : ""),
        );
      } else {
        setErrorMessage("Could not reach the backend. Check that it is running, then try again.");
      }
      setPhase("failed");
    }
  };

  const handleSend = (audio: Blob) => {
    const next = [...recordings, audio];
    setRecordings(next);
    if (next.length < CALIBRATION_WORDS.length) {
      setIndex(next.length);
    } else {
      void submit(next);
    }
  };

  const restart = () => {
    setIndex(0);
    setRecordings([]);
    setResult(null);
    setErrorMessage(null);
    setPhase("recording");
  };

  return (
    <main className="stage-three">
      <section className="practice-preview" aria-labelledby="calibration-heading">
        <div className="practice-header">
          <div>
            <p className="eyebrow">Voice check</p>
            <h1 id="calibration-heading">Voice check</h1>
          </div>
          <span>{Math.min(recordings.length + 1, CALIBRATION_WORDS.length)} of {CALIBRATION_WORDS.length}</span>
        </div>

        {phase === "done" && result ? (
          <Alert className="calibration-result">
            <CheckCircle2 />
            <AlertTitle>Voice check complete</AlertTitle>
            <AlertDescription>
              Your tones can now be compared with a native speaker&apos;s.
              {result.rejected.length > 0
                ? ` (${result.rejected.map((item) => item.word).join(", ")} could not be used, but that is fine.)`
                : null}
            </AlertDescription>
            <div className="calibration-actions col-start-2">
              <Button type="button" onClick={() => onDone(result)}>
                Start practising
              </Button>
            </div>
          </Alert>
        ) : phase === "failed" ? (
          <Alert variant="destructive" className="error-state">
            <AlertCircle />
            <AlertTitle>We could not complete the voice check</AlertTitle>
            <AlertDescription>{errorMessage}</AlertDescription>
            <div className="calibration-actions col-start-2">
              <Button type="button" variant="outline" onClick={restart}>
                Record again
              </Button>
              <Button type="button" variant="link" onClick={() => onDone(null)}>
                Skip (feedback will not check tone shapes)
              </Button>
            </div>
          </Alert>
        ) : (
          <>
            <p className="calibration-intro">
              Say each word once in your normal voice, so we can learn your pitch range. Tap record, wait a moment,
              then speak.
            </p>
            <Progress value={(recordings.length / CALIBRATION_WORDS.length) * 100} className="practice-progress">
              <ProgressLabel>Voice check</ProgressLabel>
              <ProgressValue />
            </Progress>
            <PromptCard key={word.id} prompt={word} />
            <Recorder
              key={`${word.id}-recorder`}
              onSend={handleSend}
              submissionStatus={phase === "checking" ? "analysing" : undefined}
              unit="word"
              sendLabel={index === CALIBRATION_WORDS.length - 1 ? "Finish" : "Next"}
            />
            {phase === "recording" && confirmingSkip ? (
              <Alert className="calibration-skip-warning">
                <AlertTriangle />
                <AlertTitle>Skip the voice check?</AlertTitle>
                <AlertDescription>
                  Without it, your tones can&apos;t be compared with a native speaker&apos;s. Feedback will only use
                  what the speech recogniser heard, so it may miss tone mistakes. It takes about a minute.
                </AlertDescription>
                <div className="calibration-actions col-start-2">
                  <Button type="button" onClick={() => setConfirmingSkip(false)}>
                    Do the voice check
                  </Button>
                  <Button type="button" variant="outline" onClick={() => onDone(null)}>
                    Skip anyway
                  </Button>
                </div>
              </Alert>
            ) : phase === "recording" ? (
              <Button type="button" variant="link" className="calibration-skip" onClick={() => setConfirmingSkip(true)}>
                Skip voice check
              </Button>
            ) : null}
          </>
        )}
      </section>
    </main>
  );
}
