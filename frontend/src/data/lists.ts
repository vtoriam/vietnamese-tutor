import type { Prompt } from "@/components/PromptCard";
import listA from "@/data/list_a.json";
import listB from "@/data/list_b.json";
import practice from "@/data/practice.json";
import demo from "@/data/demo.json";
import finalDemo from "@/data/final_demo.json";

// All items come from the native reference speaker's 100-phrase set; each id is
// "native_<phrase number>", which the backend uses to find the reference data and audio.
// The three lists do not share any items, and none uses the calibration words (ma, má, ...).
export type ListId = "A" | "B" | "practice" | "demo1" | "demo2" | "demo3" | "final";

export type PracticeList = {
  id: ListId;
  name: string;
  description: string;
  prompts: Prompt[];
  /** Only shown with ?dev in the address. */
  devOnly?: boolean;
};

export const PRACTICE_LISTS: PracticeList[] = [
  {
    id: "A",
    name: "List A",
    description: "16 items: the six tones on “ta”, then words and phrases from easy to hard.",
    prompts: listA as Prompt[],
  },
  {
    id: "B",
    name: "List B",
    description: "16 items: the six tones on “la”, then words and phrases from easy to hard.",
    prompts: listB as Prompt[],
  },
  {
    id: "practice",
    name: "Practice",
    description: "18 items in three topics: pronouns, common phrases and food.",
    prompts: practice as Prompt[],
  },
  // Developer demo sets (?dev), mixed difficulty; demo 1 (5 items) is harder, for a native
  // speaker. Each has one tone drill (tã / lạ / là), which is only kept when the voice check (calibration) was completed.
  ...(demo as { id: ListId; name: string; prompts: Prompt[] }[]).map((set) => ({
    ...set,
    description: set.id === "demo1"
      ? "Demo for a native speaker: 5 harder items (ngã tones, long sentences). Do the voice check first."
      : "Demo: 4 items, mixed difficulty. Do the voice check first.",
    devOnly: true,
  })),
  // Final presentation (?list=final, also listed with ?dev): a tone drill to say right and then wrong,
  // a single word, short and longer phrases with AI feedback, and a sentence, covering five of the
  // six tones and three topics, then the six-tone summary. See DEMO.md.
  {
    id: "final",
    name: "Final presentation demo",
    description: "5 items: “tá” (say it right, then flat), “Phở”, “Cảm ơn”, “Cà phê sữa đá” and “Bây giờ là mấy giờ?”. Do the voice check first.",
    prompts: finalDemo as Prompt[],
    devOnly: true,
  },
];

/** Single-word tone drills (ma/ta/la, phrases 34-51) are checked by pitch only, so they need the voice check. */
export function isToneDrill(promptId: string): boolean {
  const n = Number(promptId.replace("native_", ""));
  return n >= 34 && n <= 51;
}

/** ?list=A, ?list=B, ?list=practice or ?list=final in the address preselects a list (study links, demo). */
export function listFromUrl(): ListId | null {
  const value = new URLSearchParams(window.location.search).get("list")?.toLowerCase();
  if (value === "a") return "A";
  if (value === "b") return "B";
  if (value === "practice") return "practice";
  if (value === "demo1" || value === "demo2" || value === "demo3" || value === "final") return value;
  return null;
}
