import type { Attempt } from "@/api/client";
import type { Prompt } from "@/components/PromptCard";
import { STATUS_LABEL, wordStatus } from "@/lib/wordStatus";

type ProgressDotsProps = {
  prompts: Prompt[];
  attempts: Attempt[];
  currentIndex: number;
};

/** One dot per word: green = good, orange = needs work, grey = not tried; the current word is ringed. */
export function ProgressDots({ prompts, attempts, currentIndex }: ProgressDotsProps) {
  return (
    <ol className="progress-dots" aria-label="Progress through the list">
      {prompts.map((prompt, index) => {
        const status = wordStatus(attempts, prompt.id);
        const current = index === currentIndex;
        return (
          <li
            key={prompt.id}
            className={`progress-dot dot-${status}${current ? " dot-current" : ""}`}
            title={`${index + 1}. ${prompt.vietnamese}: ${STATUS_LABEL[status]}`}
            aria-label={`${index + 1}. ${prompt.vietnamese}: ${STATUS_LABEL[status]}${current ? " (current)" : ""}`}
            aria-current={current ? "step" : undefined}
          />
        );
      })}
    </ol>
  );
}
