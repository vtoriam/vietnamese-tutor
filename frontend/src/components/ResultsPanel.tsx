import { ChevronDown, ChevronUp } from "lucide-react";
import { useState } from "react";
import type { Attempt } from "@/api/client";
import type { components } from "@/api/types";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { unitLabel, type Unit } from "@/lib/unitLabel";

type Feedback = components["schemas"]["Feedback"];
type FeedbackItem = components["schemas"]["FeedbackItem"];

const diagramUrls = import.meta.glob<string>("../../vocal-tract-diagrams/**/*.png", {
  eager: true,
  import: "default",
  query: "?url",
});

type ResultsPanelProps = {
  attempt: Attempt;
  targetText: string;
  audioUrl: string;
  attemptNumber: number;
  previousAttempts: Attempt[];
  onTryAgain: () => void;
  onNextUnit: () => void;
  unit: Unit;
};

const categoryLabels: Record<FeedbackItem["category"], string> = {
  tone: "Tone",
  initial_consonant: "Initial consonant",
  final_consonant: "Final consonant",
  other: "Other",
};

function isHighlightedTarget(index: number, items: FeedbackItem[]) {
  return items.some((item) => item.word_index === index);
}

function isHighlightedHeard(word: string, items: FeedbackItem[]) {
  return items.some((item) => item.heard?.toLowerCase() === word.toLowerCase());
}

function WordChip({ highlighted, children }: { highlighted: boolean; children: string }) {
  return <span className={`word-chip ${highlighted ? "word-chip-highlighted" : ""}`}>{children}</span>;
}

const clean = (word: string) => word.toLowerCase().replace(/[.,!?;:"']/g, "").trim();

type PronunciationDiagram = {
  label: string;
  url: string;
};

const initialDiagrams: Record<string, string> = {
  "đ": "initial_consonants/vietnamese_d_stroke_northern_vocal_tract.png",
  kh: "initial_consonants/vietnamese_kh_northern_vocal_tract.png",
  ng: "initial_consonants/vietnamese_ng_vocal_tract.png",
  ngh: "initial_consonants/vietnamese_ng_vocal_tract.png",
  nh: "initial_consonants/vietnamese_nh_vocal_tract.png",
  ch: "initial_consonants/vietnamese_tr_ch_northern_vocal_tract.png",
  tr: "initial_consonants/vietnamese_tr_ch_northern_vocal_tract.png",
};

const finalDiagrams: Record<string, string> = {
  c: "final_consonants/vietnamese_final_c_ch_northern_vocal_tract.png",
  ch: "final_consonants/vietnamese_final_c_ch_northern_vocal_tract.png",
  ng: "final_consonants/vietnamese_final_ng_northern_vocal_tract.png",
  nh: "final_consonants/vietnamese_final_nh_northern_vocal_tract.png",
  p: "final_consonants/vietnamese_final_p_northern_vocal_tract.png",
  t: "final_consonants/vietnamese_final_t_northern_vocal_tract.png",
};

const vowelDiagrams: Record<string, string> = {
  i: "vowels/vowel_01_i.png",
  ê: "vowels/vowel_02_e_circ.png",
  e: "vowels/vowel_03_e.png",
  ư: "vowels/vowel_04_u_horn.png",
  ơ: "vowels/vowel_05_o_horn.png",
  â: "vowels/vowel_06_a_circ.png",
  a: "vowels/vowel_07_a.png",
  ă: "vowels/vowel_08_a_breve.png",
  u: "vowels/vowel_09_u.png",
  ô: "vowels/vowel_10_o_circ.png",
  o: "vowels/vowel_11_o.png",
};

const initials = [
  "ngh", "ng", "nh", "ph", "th", "tr", "ch", "kh", "gh", "gi", "qu",
  "b", "c", "d", "đ", "g", "h", "k", "l", "m", "n", "p", "r", "s", "t", "v", "x",
];
const finals = ["ng", "nh", "ch", "c", "m", "n", "p", "t"];
const toneMarks = /[\u0300\u0301\u0303\u0309\u0323]/g;

function getPronunciationDiagrams(item: FeedbackItem): PronunciationDiagram[] {
  const syllable = clean(item.expected)
    .normalize("NFD")
    .replace(toneMarks, "")
    .normalize("NFC");
  const initial = initials.find((sound) => syllable.startsWith(sound)) ?? "";
  const afterInitial = syllable.slice(initial.length);
  const final = finals.find((sound) => afterInitial.endsWith(sound) && afterInitial.length > sound.length) ?? "";
  const vowelText = afterInitial.slice(0, afterInitial.length - final.length);
  const category = item.category;
  const includesInitial = category === "initial_consonant" || category === "other";
  const includesFinal = category === "final_consonant" || category === "other";
  const includesVowel = category === "tone" || category === "other";
  const sounds: Array<{ label: string; path: string | undefined }> = [];

  if (includesInitial && initialDiagrams[initial]) {
    sounds.push({ label: `Initial consonant: ${initial}`, path: initialDiagrams[initial] });
  }
  if (includesVowel) {
    for (const vowel of new Set(Array.from(vowelText, (letter) => letter === "y" ? "i" : letter))) {
      if (vowelDiagrams[vowel]) {
        sounds.push({ label: `Vowel: ${vowel}`, path: vowelDiagrams[vowel] });
      }
    }
  }
  if (includesFinal && finalDiagrams[final]) {
    sounds.push({ label: `Final consonant: ${final}`, path: finalDiagrams[final] });
  }

  return sounds.flatMap(({ label, path }) => {
    const url = path ? diagramUrls[`../../vocal-tract-diagrams/${path}`] : undefined;
    return url ? [{ label, url }] : [];
  });
}

function FeedbackCard({ item }: { item: FeedbackItem }) {
  const diagrams = getPronunciationDiagrams(item);

  return (
    <article className="feedback-card">
      <div className="feedback-title">
        <strong>{item.expected}</strong>
        <Badge variant="outline">{categoryLabels[item.category]}</Badge>
      </div>
      {item.heard && clean(item.heard) !== clean(item.expected) ? (
        <p className="feedback-heard">
          Expected “{item.expected}”, heard “{item.heard}”.
        </p>
      ) : null}
      <p>{item.explanation}</p>
      <p className="feedback-tip">
        <strong>Tip:</strong> {item.tip}
      </p>
      {diagrams.length > 0 ? (
        <div className="pronunciation-diagrams">
          <p className="pronunciation-diagrams-label">Pronunciation diagrams for {item.expected}</p>
          <div className="pronunciation-diagram-list">
            {diagrams.map((diagram) => (
              <figure key={`${diagram.label}-${diagram.url}`}>
                <img src={diagram.url} alt={`${diagram.label} vocal tract`} loading="lazy" />
                <figcaption>{diagram.label}</figcaption>
              </figure>
            ))}
          </div>
        </div>
      ) : null}
      {item.estimated_from_transcript ? <p className="estimated-label">Estimated from transcript</p> : null}
    </article>
  );
}

function AttemptHistory({ attempts }: { attempts: Attempt[] }) {
  const [expanded, setExpanded] = useState(false);

  if (attempts.length === 0) {
    return null;
  }

  return (
    <div className="attempt-history">
      <button type="button" onClick={() => setExpanded((current) => !current)} aria-expanded={expanded}>
        <span>Earlier attempts ({attempts.length})</span>
        {expanded ? <ChevronUp aria-hidden="true" /> : <ChevronDown aria-hidden="true" />}
      </button>
      {expanded ? (
        <div className="attempt-history-list">
          {[...attempts].reverse().map((previous, index) => (
            <div key={previous.attempt_id}>
              Attempt {attempts.length - index} · {previous.feedback?.items.length ?? 0} issues
            </div>
          ))}
        </div>
      ) : null}
    </div>
  );
}

export function ResultsPanel({
  attempt,
  targetText,
  audioUrl,
  attemptNumber,
  previousAttempts,
  onTryAgain,
  onNextUnit,
  unit,
}: ResultsPanelProps) {
  const feedback: Feedback = attempt.feedback ?? { summary: "Recording checked.", items: [] };
  const targetWords = targetText.split(/\s+/).filter(Boolean);
  const heardWords = (attempt.transcript ?? "").split(/\s+/).filter(Boolean);

  return (
    <section className="results-panel" aria-labelledby="results-heading">
      <div className="practice-header">
        <div>
          <p className="eyebrow">Attempt {attemptNumber}</p>
          <h1 id="results-heading">Results</h1>
        </div>
        <span>{unitLabel(unit)}</span>
      </div>

      <div className="results-comparison">
        <div>
          <span className="results-label">Target</span>
          <div className="word-row target-word-row">
            {targetWords.map((word, index) => (
              <WordChip key={`${word}-${index}`} highlighted={isHighlightedTarget(index, feedback.items)}>
                {word}
              </WordChip>
            ))}
            <audio
              className="target-audio"
              controls
              preload="none"
              src={audioUrl}
              aria-label={`Reference audio for ${targetText}`}
            />
          </div>
        </div>
        {attempt.transcript ? (
          <div>
            <span className="results-label">Heard (transcript)</span>
            <div className="word-row">
              {heardWords.map((word, index) => (
                <WordChip key={`${word}-${index}`} highlighted={isHighlightedHeard(word, feedback.items)}>
                  {word}
                </WordChip>
              ))}
            </div>
          </div>
        ) : null}
      </div>

      <div className="summary-card">{feedback.summary}</div>

      {feedback.items.length > 0 ? (
        feedback.items.map((item) => <FeedbackCard key={`${item.word_index}-${item.expected}`} item={item} />)
      ) : (
        <div className="no-issues-card">No pronunciation issues found. Great work!</div>
      )}

      <div className="results-actions">
        <Button type="button" onClick={onTryAgain}>
          Try again
        </Button>
        <Button type="button" variant="outline" onClick={onNextUnit}>
          Next {unitLabel(unit)}
        </Button>
      </div>
      <AttemptHistory attempts={previousAttempts} />
    </section>
  );
}