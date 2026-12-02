import type { Attempt } from "@/api/client";
import type { components } from "@/api/types";

type ToneCheck = components["schemas"]["ToneCheck"];
type Tone = ToneCheck["tone"];

const TONES: Tone[] = ["ngang", "sắc", "huyền", "hỏi", "ngã", "nặng"];
const TONE_NAMES: Record<Tone, string> = {
  ngang: "level",
  sắc: "rising",
  huyền: "low falling",
  hỏi: "dipping",
  ngã: "broken rising",
  nặng: "low, short and heavy",
};
const TONE_SHAPES: Record<Tone, string> = {
  ngang: "stays flat the whole way",
  sắc: "goes up at the end",
  huyền: "starts low and slowly goes down",
  hỏi: "dips down and comes back up a little",
  ngã: "goes up, with a little catch in the middle",
  nặng: "drops quickly and stops short",
};

type ToneStats = { tone: Tone; right: number; total: number; shapes: string[]; soundedLike: Tone[] };

function mostCommon<T>(values: T[]): [T, number] | null {
  const counts = new Map<T, number>();
  for (const v of values) counts.set(v, (counts.get(v) ?? 0) + 1);
  let best: [T, number] | null = null;
  for (const entry of counts) if (!best || entry[1] > best[1]) best = entry;
  return best;
}

/** Tone results from each word's latest attempt (what the learner finished with). */
function collect(attempts: Attempt[]): ToneStats[] {
  const latest = new Map<string, Attempt>();
  for (const attempt of attempts) {
    if (attempt.status === "done") latest.set(attempt.prompt_id, attempt);
  }
  const stats = new Map<Tone, ToneStats>();
  for (const attempt of latest.values()) {
    for (const check of attempt.feedback?.tone_check ?? []) {
      if (check.result === "unclear") continue;
      const s = stats.get(check.tone) ?? { tone: check.tone, right: 0, total: 0, shapes: [], soundedLike: [] };
      s.total += 1;
      if (check.result === "right") {
        s.right += 1;
      } else {
        if (check.your_shape) s.shapes.push(check.your_shape);
        if (check.sounded_like) s.soundedLike.push(check.sounded_like);
      }
      stats.set(check.tone, s);
    }
  }
  return TONES.flatMap((tone) => (stats.has(tone) ? [stats.get(tone)!] : []));
}

function toneAdvice(s: ToneStats): string {
  const wrong = s.total - s.right;
  const parts: string[] = [];
  const shape = mostCommon(s.shapes);
  if (shape && shape[1] >= Math.max(1, wrong / 2)) {
    parts.push(`When it was off, your voice usually ${shape[0]}.`);
  }
  const like = mostCommon(s.soundedLike);
  if (like) {
    parts.push(`It often sounded like ${like[0]} (${TONE_NAMES[like[0]]}).`);
  }
  parts.push(`Remember: ${s.tone} ${TONE_SHAPES[s.tone]}.`);
  return parts.join(" ");
}

/** A few plain-English patterns across all tones. */
function trends(all: ToneStats[]): string[] {
  const out: string[] = [];
  const rate = (tones: Tone[]) => {
    const group = all.filter((s) => tones.includes(s.tone));
    const total = group.reduce((n, s) => n + s.total, 0);
    return total ? group.reduce((n, s) => n + s.right, 0) / total : null;
  };
  const rising = rate(["sắc", "ngã"]);
  const falling = rate(["huyền", "nặng"]);
  if (rising !== null && falling !== null && Math.abs(rising - falling) >= 0.25) {
    out.push(
      rising < falling
        ? "Tones that go up (sắc, ngã) were harder for you than tones that go down. Try exaggerating the rise."
        : "Tones that go down (huyền, nặng) were harder for you than tones that go up. Let your voice drop lower.",
    );
  }

  const movingWrong = all.filter((s) => s.tone !== "ngang").flatMap((s) => s.shapes);
  const flat = movingWrong.filter((shape) => shape === "stayed fairly flat").length;
  if (movingWrong.length >= 2 && flat / movingWrong.length >= 0.5) {
    out.push("Your voice often stayed flat on tones that should move. Vietnamese tones need bigger pitch movements than English, so don't be shy about exaggerating.");
  }

  const confusions = all.flatMap((s) => s.soundedLike.map((like) => `${s.tone}→${like}`));
  const pair = mostCommon(confusions);
  if (pair && pair[1] >= 2) {
    const [from, to] = pair[0].split("→") as [Tone, Tone];
    out.push(`You mixed up ${from} and ${to} most often. Listen to the native audio for both and notice the difference: ${from} ${TONE_SHAPES[from]}, while ${to} ${TONE_SHAPES[to]}.`);
  }

  const nang = all.find((s) => s.tone === "nặng");
  if (nang && nang.total - nang.right >= 2) {
    out.push("Nặng needs a sudden stop at the end. Try cutting the sound off sharply.");
  }
  return out;
}

export function ToneSummary({ attempts }: { attempts: Attempt[] }) {
  const all = collect(attempts);
  if (all.length === 0) {
    return (
      <div className="tone-summary">
        <h2>Your tones</h2>
        <p className="tone-summary-note">No tone results this time. Do the voice check at the start to get a tone summary.</p>
      </div>
    );
  }

  const good = all.filter((s) => s.right / s.total >= 0.5);
  const struggled = all.filter((s) => s.right / s.total < 0.5);
  const patterns = trends(all);

  return (
    <div className="tone-summary">
      <h2>Your tones</h2>
      <p className="tone-summary-headline">
        You got <strong>{good.length} of {all.length === 6 ? "the 6" : `the ${all.length}`} tones</strong> right
        {all.length < 6 ? " that came up in this list" : ""}.
      </p>
      <p className="tone-summary-note">Based on your last try at each word.</p>

      <ul className="tone-summary-grid">
        {TONES.map((tone) => {
          const s = all.find((x) => x.tone === tone);
          const status = !s ? "none" : s.right / s.total >= 0.5 ? "good" : "work";
          return (
            <li key={tone} className={`tone-chip tone-${status}`}>
              <strong>{tone}</strong>
              <span>{TONE_NAMES[tone]}</span>
              <span className="tone-chip-score">{s ? `${s.right} of ${s.total} right` : "not practised"}</span>
            </li>
          );
        })}
      </ul>

      {struggled.length > 0 ? (
        <>
          <h3>Tones to work on</h3>
          {struggled.map((s) => (
            <p key={s.tone} className="tone-summary-advice">
              <strong>{s.tone} ({TONE_NAMES[s.tone]}):</strong> {toneAdvice(s)}
            </p>
          ))}
        </>
      ) : (
        <p className="tone-summary-advice">Every tone you practised was mostly right. Nice work!</p>
      )}

      {patterns.length > 0 ? (
        <>
          <h3>Patterns we noticed</h3>
          <ul className="tone-summary-trends">
            {patterns.map((p) => <li key={p}>{p}</li>)}
          </ul>
        </>
      ) : null}
    </div>
  );
}
