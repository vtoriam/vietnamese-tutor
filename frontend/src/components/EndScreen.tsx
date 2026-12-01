import { Button } from "@/components/ui/button";
import { useState } from "react";
import type { Attempt } from "@/api/client";
import type { Prompt } from "@/components/PromptCard";
import { ToneSummary } from "@/components/ToneSummary";
import { unitLabel } from "@/lib/unitLabel";
import { latestDone, STATUS_LABEL, wordStatus } from "@/lib/wordStatus";

type EndScreenProps = {
  prompts: Prompt[];
  attempts: Attempt[];
  onPracticeAgain: () => void;
  listName?: string;
};

export function EndScreen({ prompts, attempts, onPracticeAgain, listName }: EndScreenProps) {
  const [finished, setFinished] = useState(false);
  const surveyUrl = import.meta.env.VITE_SURVEY_URL as string | undefined;

  return (
    <main className="stage-one">
      <section className="setup-card end-card" aria-labelledby="end-heading">
        <p className="eyebrow">Complete</p>
        <h1 id="end-heading">
          {listName ?? unitLabel(prompts[0].unit).replace(/^./, (letter) => letter.toUpperCase())} complete
        </h1>
        <p className="intro">Here is a summary of your attempts.</p>
        <ToneSummary attempts={attempts} />
        <h2 className="end-attempts-heading">Each word</h2>
        <div className="end-summary-list">
          {prompts.map((prompt) => {
            const promptAttempts = attempts.filter((attempt) => attempt.prompt_id === prompt.id);
            const latest = latestDone(attempts, prompt.id);
            const status = wordStatus(attempts, prompt.id);
            const tones = latest?.feedback?.tone_check ?? [];
            return (
              <div className={`end-summary-row end-${status}`} key={prompt.id}>
                <div className="end-row-top">
                  <strong>{prompt.vietnamese}</strong>
                  <span className={`status-badge status-${status}`}>
                    {status === "good" ? "✓ " : ""}{STATUS_LABEL[status]}
                  </span>
                </div>
                {tones.length > 0 ? (
                  <div className="end-row-tones" aria-label="Tone of each word">
                    {tones.map((check) => (
                      <span key={check.word_index} className={`tone-pill tone-pill-${check.result}`}
                        title={`${check.syllable}: ${check.tone} tone, ${check.result}`}>
                        {check.syllable} {check.result === "right" ? "✓" : check.result === "wrong" ? "✗" : "?"}
                      </span>
                    ))}
                  </div>
                ) : null}
                <span className="end-row-tries">
                  {promptAttempts.length} {promptAttempts.length === 1 ? "try" : "tries"}
                </span>
                {latest?.feedback?.summary ? (
                  <details className="end-row-details">
                    <summary>Details</summary>
                    <p>{latest.feedback.summary}</p>
                  </details>
                ) : null}
              </div>
            );
          })}
        </div>
        <div className="end-actions">
          <Button type="button" onClick={onPracticeAgain}>Practice again</Button>
          <Button type="button" variant="outline" onClick={() => setFinished(true)} disabled={finished}>
            {finished ? "Finished" : "Finish"}
          </Button>
          {surveyUrl ? <a href={surveyUrl} target="_blank" rel="noreferrer">Open survey</a> : null}
        </div>
      </section>
    </main>
  );
}
