import type { Attempt } from "@/api/client";

/** good = last try had no issues, work = last try had issues, none = not tried yet */
export type WordStatus = "good" | "work" | "none";

export function latestDone(attempts: Attempt[], promptId: string): Attempt | undefined {
  return attempts.filter((a) => a.prompt_id === promptId && a.status === "done").at(-1);
}

export function wordStatus(attempts: Attempt[], promptId: string): WordStatus {
  const latest = latestDone(attempts, promptId);
  if (!latest) return "none";
  const issues = latest.feedback?.items.length ?? 0;
  const toneWrong = (latest.feedback?.tone_check ?? []).some((check) => check.result === "wrong");
  return issues === 0 && !toneWrong ? "good" : "work";
}

export const STATUS_LABEL: Record<WordStatus, string> = {
  good: "Good",
  work: "Needs work",
  none: "Not tried",
};
