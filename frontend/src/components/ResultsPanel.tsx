import { ChevronDown, ChevronLeft, ChevronRight, ChevronUp } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import type { Attempt } from "@/api/client";
import type { components } from "@/api/types";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { PitchCharts } from "@/components/PitchChart";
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
  myRecording?: Blob | null;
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
  howTo: string;
};

// What each diagram shows, in plain words (the labels on the pictures use terms like "larynx").
const howToSay: Record<string, string> = {
  "initial:đ": "Touch your tongue tip just behind your top teeth. Your voice hums the whole time, and almost no air comes out. It's a soft d, never a hard English 'd'.",
  "initial:kh": "Lift the back of your tongue close to the roof of your mouth without touching it, then breathe out roughly, like the end of Scottish 'loch'.",
  "initial:ng": "Press the back of your tongue up against the back of the roof of your mouth and hum through your nose, like the end of 'sing'. Then open into the vowel.",
  "initial:ngh": "Press the back of your tongue up against the back of the roof of your mouth and hum through your nose, like the end of 'sing'. Then open into the vowel.",
  "initial:nh": "Press the middle of your tongue flat against the roof of your mouth and hum through your nose, like the 'ny' in 'canyon'.",
  "initial:ch": "Touch the middle of your tongue (not the tip) to the roof of your mouth, then let go softly with no puff of air.",
  "initial:tr": "In the North, tr is said like ch: touch the middle of your tongue to the roof of your mouth, then let go softly with no puff of air.",
  "final:c": "Close the back of your tongue against the roof of your mouth and stay there. The sound just stops, with no puff.",
  "final:ch": "Close your tongue against the roof of your mouth and stay there. The sound just stops, with no puff.",
  "final:ng": "Finish by closing the back of your tongue against the roof of your mouth and humming through your nose, like the end of 'sing'.",
  "final:nh": "Finish by raising the middle of your tongue to the roof of your mouth and humming through your nose.",
  "final:p": "Finish by closing your lips and keep them closed. The sound stops; don't open them again.",
  "final:t": "Finish with your tongue tip touching behind your top teeth and keep it there. The sound just stops.",
  "vowel:i": "Spread your lips and keep your tongue high and forward, like 'ee' in 'see'.",
  "vowel:ê": "Spread your lips, tongue fairly high and forward, like the 'ay' in 'hey' held steady without sliding.",
  "vowel:e": "Open your mouth wider with your tongue forward and low, like 'e' in 'bed' but more open.",
  "vowel:ư": "Spread your lips (don't round them) and pull your tongue high and back. It's like saying 'oo' while smiling.",
  "vowel:ơ": "Relax your lips and keep your tongue in the middle of your mouth, like 'u' in 'fur' without the r.",
  "vowel:â": "Like ơ but short: relaxed lips and a quick 'uh'.",
  "vowel:a": "Open your mouth wide with your tongue low, like 'a' in 'father'.",
  "vowel:ă": "Same mouth as a (wide open, tongue low), but cut it very short.",
  "vowel:u": "Round your lips and push them forward, tongue high and back, like 'oo' in 'food'.",
  "vowel:ô": "Round your lips, tongue fairly high and back, like 'oh' held steady without sliding into 'ow'.",
  "vowel:o": "Open your mouth with lips slightly rounded, like 'aw' in 'saw'.",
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
  const sounds: Array<{ label: string; path: string | undefined; key: string }> = [];

  if (includesInitial && initialDiagrams[initial]) {
    sounds.push({ label: `First sound: ${initial}`, path: initialDiagrams[initial], key: `initial:${initial}` });
  }
  if (includesVowel) {
    for (const vowel of new Set(Array.from(vowelText, (letter) => letter === "y" ? "i" : letter))) {
      if (vowelDiagrams[vowel]) {
        sounds.push({ label: `Vowel: ${vowel}`, path: vowelDiagrams[vowel], key: `vowel:${vowel}` });
      }
    }
  }
  if (includesFinal && finalDiagrams[final]) {
    sounds.push({ label: `Ending sound: ${final}`, path: finalDiagrams[final], key: `final:${final}` });
  }

  return sounds.flatMap(({ label, path, key }) => {
    const url = path ? diagramUrls[`../../vocal-tract-diagrams/${path}`] : undefined;
    return url ? [{ label, url, howTo: howToSay[key] ?? "" }] : [];
  });
}

/** Browser URL for a recorded Blob, released when it changes or the panel closes. */
function useObjectUrl(blob?: Blob | null): string | null {
  const [url, setUrl] = useState<string | null>(null);
  useEffect(() => {
    if (!blob) {
      setUrl(null);
      return;
    }
    const next = URL.createObjectURL(blob);
    setUrl(next);
    return () => URL.revokeObjectURL(next);
  }, [blob]);
  return url;
}

function DiagramCarousel({ diagrams, word }: { diagrams: PronunciationDiagram[]; word: string }) {
  const [index, setIndex] = useState(0);
  const touchStartX = useRef<number | null>(null);
  const count = diagrams.length;
  const current = diagrams[Math.min(index, count - 1)];
  const go = (step: number) => setIndex((i) => (i + step + count) % count);

  return (
    <div
      className="diagram-carousel"
      tabIndex={0}
      aria-roledescription="carousel"
      aria-label={`How to make the sounds in ${word}`}
      onKeyDown={(event) => {
        if (event.key === "ArrowLeft") go(-1);
        if (event.key === "ArrowRight") go(1);
      }}
      onTouchStart={(event) => {
        touchStartX.current = event.touches[0].clientX;
      }}
      onTouchEnd={(event) => {
        if (touchStartX.current === null) return;
        const moved = event.changedTouches[0].clientX - touchStartX.current;
        if (Math.abs(moved) > 40) go(moved < 0 ? 1 : -1);   // swipe
        touchStartX.current = null;
      }}
    >
      <div className="diagram-carousel-header">
        <p className="pronunciation-diagrams-label">How to make the sounds in “{word}”</p>
        {count > 1 ? <span className="diagram-carousel-count">{index + 1} of {count}</span> : null}
      </div>

      <figure aria-live="polite">
        <figcaption>
          <strong>{current.label}</strong>
          {current.howTo ? <span>{current.howTo}</span> : null}
        </figcaption>
        <a href={current.url} target="_blank" rel="noreferrer" title="Open full size">
          <img src={current.url} alt={`Side view of the mouth for ${current.label}`} />
        </a>
      </figure>

      {count > 1 ? (
        <div className="diagram-carousel-controls">
          <Button type="button" variant="outline" size="icon" onClick={() => go(-1)} aria-label="Previous sound">
            <ChevronLeft />
          </Button>
          <div className="diagram-carousel-dots">
            {diagrams.map((diagram, i) => (
              <button
                key={diagram.label}
                type="button"
                className={i === index ? "active" : ""}
                onClick={() => setIndex(i)}
                aria-label={`Show ${diagram.label}`}
                aria-current={i === index}
              />
            ))}
          </div>
          <Button type="button" variant="outline" size="icon" onClick={() => go(1)} aria-label="Next sound">
            <ChevronRight />
          </Button>
        </div>
      ) : null}
    </div>
  );
}

function FeedbackCard({ item }: { item: FeedbackItem }) {
  const diagrams = getPronunciationDiagrams(item);
  const [showHow, setShowHow] = useState(false);

  return (
    <article className={`feedback-card${showHow ? " feedback-card-open" : ""}`}>
      <div className="feedback-text">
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
          <Button
            type="button"
            variant="outline"
            size="sm"
            className="show-how-button"
            onClick={() => setShowHow((open) => !open)}
            aria-expanded={showHow}
          >
            {showHow ? "Hide pictures" : "Show me how"}
            {showHow ? <ChevronUp aria-hidden="true" /> : <ChevronDown aria-hidden="true" />}
          </Button>
        ) : null}
        {item.estimated_from_transcript ? <p className="estimated-label">Estimated from transcript</p> : null}
      </div>
      {diagrams.length > 0 && showHow ? (
        <div className="pronunciation-diagrams">
          <DiagramCarousel diagrams={diagrams} word={item.expected} />
        </div>
      ) : null}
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
  myRecording,
  onTryAgain,
  onNextUnit,
  unit,
}: ResultsPanelProps) {
  const feedback: Feedback = attempt.feedback ?? { summary: "Recording checked.", items: [] };
  const targetWords = targetText.split(/\s+/).filter(Boolean);
  const heardWords = (attempt.transcript ?? "").split(/\s+/).filter(Boolean);
  const myAudioUrl = useObjectUrl(myRecording);
  // Native audio is offered only when the feedback says listening would help (the LLM decides),
  // and it may be switched off on the server (speaker consent): hide the player if it won't load.
  const [nativeLoads, setNativeLoads] = useState(true);
  const nativeAvailable = feedback.play_native_audio === true && nativeLoads;
  const nativeRef = useRef<HTMLAudioElement>(null);
  const mineRef = useRef<HTMLAudioElement>(null);

  // Play the native speaker, then the learner's own attempt, so they can hear the difference.
  const playBoth = () => {
    const native = nativeRef.current;
    const mine = mineRef.current;
    if (!native || !mine) return;
    mine.pause();
    native.currentTime = 0;
    native.onended = () => {
      native.onended = null;
      mine.currentTime = 0;
      void mine.play();
    };
    void native.play();
  };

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
          </div>
        </div>
        <div className="listen-compare">
          {nativeAvailable ? (
            <div>
              <span className="results-label">Native speaker</span>
              <audio
                ref={nativeRef}
                controls
                preload="auto"
                src={audioUrl}
                aria-label={`Native audio for ${targetText}`}
                onError={() => setNativeLoads(false)}
              />
            </div>
          ) : null}
          {myAudioUrl ? (
            <div>
              <span className="results-label">Your recording</span>
              <audio ref={mineRef} controls preload="auto" src={myAudioUrl} aria-label="Your recording" />
            </div>
          ) : null}
          {myAudioUrl && nativeAvailable ? (
            <Button type="button" variant="outline" size="sm" onClick={playBoth}>
              Play native, then mine
            </Button>
          ) : null}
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

      <PitchCharts checks={feedback.tone_check ?? []} />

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