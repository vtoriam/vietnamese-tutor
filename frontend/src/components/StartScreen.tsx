import { Mic } from "lucide-react";
import { useState } from "react";
import { Button } from "@/components/ui/button";
import type { LlmModel } from "@/api/client";
import type { ListId, PracticeList } from "@/data/lists";
import { unitPluralLabel, type Unit } from "@/lib/unitLabel";
import { RAW_AUDIO } from "@/hooks/useRecorder";

type StartScreenProps = {
  onBegin: () => Promise<void>;
  isStarting: boolean;
  startError: string | null;
  unit: Unit;
  lists: PracticeList[];
  selectedListId: ListId | null;
  onSelectList: (id: ListId) => void;
  /** Developer/demo only (shown with ?dev in the address): which model writes the feedback. */
  llmModel?: LlmModel | null;
  onSelectModel?: (model: LlmModel | null) => void;
  /** Developer/demo only: switch the research survey off for this session. */
  surveyOn?: boolean;
  onToggleSurvey?: (on: boolean) => void;
  /** Developer only: where the reference-speaker recording page is (shown as a link under the pickers). */
  referenceRecordingHref?: string;
  /** Where the preview of the new version lives. One-way: the preview has no link back to this screen. */
  v2PreviewHref?: string;
};

const MODEL_OPTIONS: { value: LlmModel | ""; label: string }[] = [
  { value: "", label: "Server default" },
  { value: "claude-haiku-5-5", label: "Haiku 5.5 (fastest)" },
  { value: "claude-sonnet-5-5", label: "Sonnet 5.5" },
  { value: "claude-opus-5-5", label: "Opus 5.5 (strongest, slowest)" },
];

export function StartScreen({ onBegin, isStarting, startError, unit, lists, selectedListId, onSelectList, llmModel, onSelectModel, surveyOn = true, onToggleSurvey, referenceRecordingHref, v2PreviewHref }: StartScreenProps) {
  const [micStatus, setMicStatus] = useState<"Not tested" | "Mic works">("Not tested");
  const [micTesting, setMicTesting] = useState(false);

  const checkMicrophone = async () => {
    setMicTesting(true);
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: RAW_AUDIO });
      await new Promise((resolve) => window.setTimeout(resolve, 2_000));
      stream.getTracks().forEach((track) => track.stop());
      setMicStatus("Mic works");
    } catch {
      setMicStatus("Not tested");
    } finally {
      setMicTesting(false);
    }
  };

  return (
    <main className="stage-one">
      <section className="setup-card" aria-labelledby="setup-heading">
        <p className="eyebrow">Vietnamese pronunciation tutor</p>
        <h1 id="setup-heading">Practice Vietnamese pronunciation</h1>
        <p className="intro">Record yourself saying {unitPluralLabel(unit)}. You will get brief feedback in English.</p>
        <div className="before-start-card">
          <strong>Before you start</strong>
          <p>Find a quiet room. Use headphones so the model voice is not picked up by your microphone.</p>
        </div>
        <div className="mic-check-card">
          <div className="card-heading">
            <strong>Microphone check</strong>
            <span>{micStatus}</span>
          </div>
          <div className={`mic-level ${micStatus === "Mic works" ? "mic-level-active" : ""}`} />
          <Button type="button" variant="outline" onClick={() => void checkMicrophone()} disabled={micTesting}>
            <Mic />
            {micTesting ? "Testing..." : "Record 2 seconds and play back"}
          </Button>
        </div>
        <fieldset className="list-picker">
          <legend>Choose a list</legend>
          {lists.map((list) => (
            <label key={list.id} className={`list-option ${selectedListId === list.id ? "list-option-selected" : ""}`}>
              <input
                type="radio"
                name="practice-list"
                value={list.id}
                checked={selectedListId === list.id}
                onChange={() => onSelectList(list.id)}
              />
              <span>
                <strong>{list.name}</strong>
                <small>{list.description}</small>
              </span>
            </label>
          ))}
        </fieldset>
        {onSelectModel ? (
          <label className="dev-model-picker">
            <span>Feedback model (developer only)</span>
            <select
              value={llmModel ?? ""}
              onChange={(event) => onSelectModel((event.target.value || null) as LlmModel | null)}
            >
              {MODEL_OPTIONS.map((option) => (
                <option key={option.value} value={option.value}>{option.label}</option>
              ))}
            </select>
          </label>
        ) : null}
        {onToggleSurvey ? (
          <label className="dev-model-picker dev-survey-toggle">
            <span>Research survey (developer only)</span>
            <span className="dev-survey-row">
              <input
                type="checkbox"
                checked={surveyOn}
                onChange={(event) => onToggleSurvey(event.target.checked)}
              />
              {surveyOn ? "On: questions after Begin, after each item and at the end" : "Off: no survey questions this session (for demos)"}
            </span>
          </label>
        ) : null}
        {referenceRecordingHref ? (
          <p className="dev-model-picker">
            <a href={referenceRecordingHref}>Record a reference speaker (developer only)</a>
          </p>
        ) : null}
        {startError ? <p className="start-error" role="alert">{startError}</p> : null}
        <Button type="button" className="begin-button" onClick={() => void onBegin()} disabled={isStarting || !selectedListId}>
          {isStarting ? "Starting..." : "Begin"}
        </Button>
        {v2PreviewHref ? (
          <a
            href={v2PreviewHref}
            className="mt-3 inline-flex min-h-11 w-full items-center justify-center rounded-lg border border-[#D1D1D1] bg-white px-4 text-sm font-medium text-[#141413] no-underline hover:bg-[#F3F1EA]"
          >
            Preview the new version (v2)
          </a>
        ) : null}
      </section>
    </main>
  );
}
