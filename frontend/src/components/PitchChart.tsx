import type { components } from "@/api/types";

type ToneCheck = components["schemas"]["ToneCheck"];

const TONE_NAMES: Record<ToneCheck["tone"], string> = {
  ngang: "level",
  sắc: "rising",
  huyền: "low falling",
  hỏi: "dipping",
  ngã: "broken rising",
  nặng: "low, short and heavy",
};

const W = 240;
const H = 140;
const PAD = { left: 14, right: 14, top: 12, bottom: 24 };

type Point = [number, number];

/** Split a line into runs of real values (no pitch = a gap in the line). */
function runs(points: (number | null)[], x: (i: number) => number, y: (v: number) => number): Point[][] {
  const out: Point[][] = [];
  let cur: Point[] = [];
  points.forEach((v, i) => {
    if (v === null || v === undefined) {
      if (cur.length) out.push(cur);
      cur = [];
    } else {
      cur.push([x(i), y(v)]);
    }
  });
  if (cur.length) out.push(cur);
  return out;
}

const path = (pts: Point[]) => pts.map(([px, py], i) => `${i ? "L" : "M"}${px.toFixed(1)},${py.toFixed(1)}`).join(" ");

/** One syllable: the native speaker's pitch (with the range we accept shaded) and the learner's. */
function SyllableChart({ check }: { check: ToneCheck }) {
  const mine = check.your_contour ?? [];
  const native = check.native_contour ?? [];
  const tol = check.native_tolerance ?? [];
  const values: number[] = [];
  native.forEach((v, i) => {
    if (v !== null) values.push(v - (tol[i] ?? 0), v + (tol[i] ?? 0));
  });
  mine.forEach((v) => {
    if (v !== null) values.push(v);
  });
  if (values.length === 0) return null;

  const lo = Math.min(...values) - 1;
  const hi = Math.max(...values) + 1;
  const n = Math.max(native.length, mine.length, 2);
  const x = (i: number) => PAD.left + (i / (n - 1)) * (W - PAD.left - PAD.right);
  const y = (v: number) => PAD.top + ((hi - v) / (hi - lo)) * (H - PAD.top - PAD.bottom);

  // shaded band = native average ± the tolerance used by the check
  const upper: Point[] = [];
  const lower: Point[] = [];
  native.forEach((v, i) => {
    if (v === null) return;
    upper.push([x(i), y(v + (tol[i] ?? 0))]);
    lower.push([x(i), y(v - (tol[i] ?? 0))]);
  });
  const band = upper.length > 1 ? `${path(upper)} ${path([...lower].reverse()).replace(/^M/, "L")} Z` : "";

  const verdict = check.result === "right" ? "✓" : check.result === "wrong" ? "✗" : "?";

  return (
    <figure className={`pitch-chart pitch-${check.result}`}>
      <figcaption>
        <strong>{check.syllable}</strong> {verdict}
        <span>{check.tone} ({TONE_NAMES[check.tone]})</span>
      </figcaption>
      <svg viewBox={`0 0 ${W} ${H}`} role="img"
        aria-label={`Pitch of ${check.syllable}: your voice ${check.your_shape ?? "could not be measured"}; native ${check.tone} tone shown as a dashed line.`}>
        {band ? <path d={band} className="pitch-band" /> : null}
        {runs(native, x, y).map((r, i) => <path key={`n${i}`} d={path(r)} className="pitch-native" />)}
        {runs(mine, x, y).map((r, i) => <path key={`m${i}`} d={path(r)} className="pitch-mine" />)}
        <text x={PAD.left} y={H - 6} className="pitch-axis">start</text>
        <text x={W - PAD.right} y={H - 6} className="pitch-axis" textAnchor="end">end</text>
      </svg>
      {check.result === "unclear" ? (
        <p className="pitch-unclear-note">
          We couldn't measure this word, so it isn't marked right or wrong. It may have been too short or
          quiet to check: try again a little slower, and hold the vowel right to the end.
        </p>
      ) : null}
    </figure>
  );
}

/** "Your pitch vs native" for every syllable that has a pitch check. */
export function PitchCharts({ checks }: { checks: ToneCheck[] }) {
  const drawable = checks.filter((c) => c.your_contour && c.native_contour);
  if (drawable.length === 0) return null;
  return (
    <section className="pitch-charts" aria-label="Your pitch compared with the native speaker">
      <div className="pitch-charts-header">
        <span className="results-label">Your pitch vs the native speaker</span>
        <span className="pitch-legend">
          <span className="legend-mine" /> You
          <span className="legend-native" /> Native
          <span className="legend-band" /> Close enough
        </span>
      </div>
      <p className="pitch-charts-hint">Higher on the picture means a higher voice. Try to keep your line inside the shaded area.</p>
      <div className="pitch-chart-list">
        {drawable.map((check) => <SyllableChart key={check.word_index} check={check} />)}
      </div>
    </section>
  );
}
