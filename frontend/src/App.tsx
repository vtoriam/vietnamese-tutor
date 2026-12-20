import "./App.css";

import { useRef, useState } from "react";
import { createSession, getPromptAudioUrl, saveSurvey, type LlmModel } from "@/api/client";
import { CalibrationScreen } from "@/components/CalibrationScreen";
import { EndScreen } from "@/components/EndScreen";
import { ErrorState } from "@/components/ErrorState";
import { PromptCard, type Prompt } from "@/components/PromptCard";
import { Recorder, type SubmissionStatus } from "@/components/Recorder";
import { ResultsPanel } from "@/components/ResultsPanel";
import { StartScreen } from "@/components/StartScreen";
import { ProgressDots } from "@/components/ProgressDots";
import { SurveyForm } from "@/components/SurveyForm";
import { NativeDemoNotice } from "@/components/NativeDemoNotice";
import { ReferenceRecordingPage } from "@/components/ReferenceRecordingPage";
import { useAttempt } from "@/hooks/useAttempt";
import { isToneDrill, listFromUrl, PRACTICE_LISTS, type ListId } from "@/data/lists";
import { BACKGROUND_QUESTIONS, FINAL_QUESTIONS, ITEM_QUESTIONS, SURVEY_ON } from "@/data/survey";

function App() {
  const [step, setStep] = useState<"start" | "notice" | "background" | "calibrate" | "practice" | "final" | "end">("start");
  const [promptIndex, setPromptIndex] = useState(0);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [isStarting, setIsStarting] = useState(false);
  const [startError, setStartError] = useState<string | null>(null);
  const [listId, setListId] = useState<ListId | null>(listFromUrl);
  const [calibrated, setCalibrated] = useState(false);
  const devMode = new URLSearchParams(window.location.search).has("dev");
  const [llmModel, setLlmModel] = useState<LlmModel | null>(null);
  // Research survey: on unless ?survey=off; in developer mode it can also be switched off on the start screen.
  const [surveyOn, setSurveyOn] = useState(SURVEY_ON);
  const [recorderInstance, setRecorderInstance] = useState(0);
  const lastAudioRef = useRef<Blob | null>(null);
  // After each word: the attempt whose feedback the learner is rating (Part B), until they submit.
  const [ratingAttemptId, setRatingAttemptId] = useState<string | null>(null);
  const attempt = useAttempt();
  const selectedList = PRACTICE_LISTS.find((list) => list.id === listId) ?? PRACTICE_LISTS[0];
  // Without the voice check the single-word tone drills can't be checked, so they are skipped.
  const prompts: Prompt[] = calibrated
    ? selectedList.prompts
    : selectedList.prompts.filter((item) => !isToneDrill(item.id));
  const skippedDrills = selectedList.prompts.length - prompts.length;
  const prompt = prompts[promptIndex];
  const promptAttempts = attempt.attempts.filter((item) => item.prompt_id === prompt.id);
  const previousAttempts = promptAttempts.filter((item) => item.attempt_id !== attempt.attempt?.attempt_id);
  const submissionStatus: SubmissionStatus | undefined =
    attempt.status === "uploading" ||
    attempt.status === "transcribing" ||
    attempt.status === "analysing"
      ? attempt.status
      : undefined;

  const handleSend = (audio: Blob) => {
    lastAudioRef.current = audio;
    void attempt.submit({
      session_id: sessionId ?? "",
      target_text: prompt.vietnamese,
      prompt_id: prompt.id,
      unit: prompt.unit,
      dialect: "north",
      feedback_language: "en",
      audio,
    });
  };

  const handleRetry = () => {
    const errorCode = attempt.error?.code;
    const recordAgain = ["NO_SPEECH_DETECTED", "AUDIO_TOO_SHORT", "AUDIO_TOO_LONG",
      "AUDIO_TOO_QUIET", "AUDIO_CLIPPED", "AUDIO_TOO_NOISY"];
    if (errorCode && recordAgain.includes(errorCode)) {
      lastAudioRef.current = null;
      attempt.reset();
      setRecorderInstance((current) => current + 1);
      return;
    }

    if (lastAudioRef.current) {
      handleSend(lastAudioRef.current);
      return;
    }

    attempt.reset();
    setRecorderInstance((current) => current + 1);
  };

  const handleNextPrompt = () => {
    if (surveyOn && attempt.attempt?.status === "done") {
      setRatingAttemptId(attempt.attempt.attempt_id);
      return;
    }
    advancePrompt();
  };

  const advancePrompt = () => {
    setRatingAttemptId(null);
    lastAudioRef.current = null;
    if (promptIndex === prompts.length - 1) {
      setStep(surveyOn ? "final" : "end");
      attempt.reset();
      return;
    }
    setPromptIndex((current) => current + 1);
    attempt.reset();
  };

  const afterBackground = () =>
    new URLSearchParams(window.location.search).has("skip_calibration") ? "practice" : "calibrate";

  const handleBegin = async () => {
    setIsStarting(true);
    setStartError(null);
    try {
      const session = await createSession(llmModel ?? undefined);
      setSessionId(session.session_id);
      // The native-speaker demo first explains the project to the speaker (in Vietnamese, with an English toggle).
      setStep(selectedList.id === "demo1" ? "notice" : surveyOn ? "background" : afterBackground());
    } catch (error) {
      const detail = error instanceof Error ? `${error.name}: ${error.message}` : String(error);
      setStartError(`Could not start the session. Check your connection and try again. (Details: ${detail})`);
    } finally {
      setIsStarting(false);
    }
  };

  // Developer-only page for recording native reference speakers: ?dev&record_reference
  if (devMode && new URLSearchParams(window.location.search).has("record_reference")) {
    return <ReferenceRecordingPage />;
  }

  if (step === "start") {
    return (
      <StartScreen
        llmModel={llmModel}
        onSelectModel={devMode ? setLlmModel : undefined}
        surveyOn={surveyOn}
        onToggleSurvey={devMode ? setSurveyOn : undefined}
        referenceRecordingHref={devMode ? "?dev&record_reference" : undefined}
        v2PreviewHref="?v2"
        onBegin={handleBegin}
        isStarting={isStarting}
        startError={startError}
        unit="phrase"
        lists={PRACTICE_LISTS.filter((list) => devMode || !list.devOnly)}
        selectedListId={listId}
        onSelectList={(id) => {
          setListId(id);
          setPromptIndex(0);
        }}
      />
    );
  }

  if (step === "notice") {
    return <NativeDemoNotice onContinue={() => setStep(surveyOn ? "background" : afterBackground())} />;
  }

  if (step === "background" && sessionId) {
    return (
      <main className="stage-one">
        <SurveyForm
          eyebrow="Before you start"
          title="About you"
          intro="A few quick questions for the research. Your answers are anonymous."
          questions={BACKGROUND_QUESTIONS}
          submitLabel="Continue"
          onSubmit={(answers) => saveSurvey({ session_id: sessionId, part: "background", list_id: selectedList.id, answers })}
          onDone={() => setStep(afterBackground())}
        />
      </main>
    );
  }

  if (step === "calibrate" && sessionId) {
    return (
      <CalibrationScreen
        sessionId={sessionId}
        onDone={(calibration) => {
          setCalibrated(calibration !== null);
          setPromptIndex(0);
          setStep("practice");
        }}
      />
    );
  }

  if (step === "final" && sessionId) {
    return (
      <main className="stage-one">
        <SurveyForm
          eyebrow="Last step"
          title="Your overall feedback"
          intro="Rate each statement from 1 (strongly disagree) to 5 (strongly agree)."
          questions={FINAL_QUESTIONS}
          submitLabel="Submit and see my summary"
          onSubmit={(answers) => saveSurvey({ session_id: sessionId, part: "final", list_id: selectedList.id, answers })}
          onDone={() => setStep("end")}
        />
      </main>
    );
  }

  if (step === "end") {
    return (
      <EndScreen
        prompts={prompts}
        listName={selectedList.name}
        attempts={attempt.attempts}
        onPracticeAgain={() => {
          lastAudioRef.current = null;
          setPromptIndex(0);
          setStep("practice");
          attempt.reset();
        }}
      />
    );
  }

  return (
    <main className="stage-three">
      <section
        className={`practice-preview${attempt.attempt?.status === "done" ? " practice-preview-wide" : ""}`}
        aria-labelledby="practice-heading"
      >
        <div className="practice-header">
          <div>
            <p className="eyebrow">{selectedList.name}</p>
            <h1 id="practice-heading">Practice</h1>
            {skippedDrills > 0 && promptIndex === 0 ? (
              <p className="skipped-note">
                {skippedDrills} single-word tone items skipped because the voice check was skipped.
              </p>
            ) : null}
          </div>
          <span>{promptIndex + 1} of {prompts.length}</span>
        </div>
        <ProgressDots
          prompts={prompts}
          attempts={attempt.attempts}
          currentIndex={promptIndex}
          onSelect={(index) => {
            setRatingAttemptId(null);
            lastAudioRef.current = null;
            attempt.reset();
            setPromptIndex(index);
          }}
        />
        {ratingAttemptId && sessionId ? (
          <SurveyForm
            key={ratingAttemptId}
            eyebrow={prompt.vietnamese}
            title="About this feedback"
            questions={ITEM_QUESTIONS}
            submitLabel={promptIndex === prompts.length - 1 ? "Finish" : "Next"}
            onSubmit={(answers) => saveSurvey({
              session_id: sessionId, part: "item", list_id: selectedList.id,
              prompt_id: prompt.id, attempt_id: ratingAttemptId, answers,
            })}
            onDone={advancePrompt}
          />
        ) : attempt.attempt?.status === "done" ? (
          <ResultsPanel
            attempt={attempt.attempt}
            targetText={prompt.vietnamese}
            audioUrl={getPromptAudioUrl(prompt.id)}
            attemptNumber={promptAttempts.length}
            previousAttempts={previousAttempts}
            myRecording={lastAudioRef.current}
            onTryAgain={attempt.reset}
            onNextUnit={handleNextPrompt}
            unit={prompt.unit}
          />
        ) : (
          <>
            <PromptCard key={prompt.id} prompt={prompt} />
            <Recorder
              key={`${prompt.id}-${promptAttempts.length}-${recorderInstance}`}
              onSend={handleSend}
              submissionStatus={submissionStatus}
              submissionFailed={attempt.error !== null}
              unit={prompt.unit}
            />
            {attempt.error ? (
              <ErrorState
                code={attempt.error.code}
                message={attempt.error.message}
                onRetry={handleRetry}
                unit={prompt.unit}
              />
            ) : null}
          </>
        )}
      </section>
    </main>
  );
}

export default App;
