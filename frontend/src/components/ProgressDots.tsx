import type { Attempt } from "@/api/client";
import type { Prompt } from "@/components/PromptCard";
import { STATUS_LABEL, wordStatus } from "@/lib/wordStatus";

type ProgressDotsProps = {
  prompts: Prompt[];
  attempts: Attempt[];
  currentIndex: number;
  /** Jump to a word. Leave out to make the dots display-only. */
  onSelect?: (index: number) => void;
};

/** One dot per word: green = good, orange = needs work, grey = not tried; the current word is ringed.
 *  Click (or Tab + Enter) a dot to jump to that word. */
export function ProgressDots({ prompts, attempts, currentIndex, onSelect }: ProgressDotsProps) {
  return (
    <ol className="progress-dots" aria-label="Words in this list">
      {prompts.map((prompt, index) => {
        const status = wordStatus(attempts, prompt.id);
        const current = index === currentIndex;
        const label = `${index + 1}. ${prompt.vietnamese}: ${STATUS_LABEL[status]}${current ? " (current)" : ""}`;
        const className = `progress-dot dot-${status}${current ? " dot-current" : ""}`;
        return (
          <li key={prompt.id}>
            {onSelect ? (
              <button
                type="button"
                className={className}
                title={`${index + 1}. ${prompt.vietnamese}: ${STATUS_LABEL[status]}`}
                aria-label={`Go to ${label}`}
                aria-current={current ? "step" : undefined}
                onClick={() => onSelect(index)}
              />
            ) : (
              <span className={className} title={label} aria-label={label} aria-current={current ? "step" : undefined} />
            )}
          </li>
        );
      })}
    </ol>
  );
}
