import type { Prompt } from "@/components/PromptCard";
import listA from "@/data/list_a.json";
import listB from "@/data/list_b.json";
import practice from "@/data/practice.json";

// All items come from the native reference speaker's 100-phrase set; each id is
// "native_<phrase number>", which the backend uses to find the reference data and audio.
// The three lists do not share any items, and none uses the calibration words (ma, má, ...).
export type ListId = "A" | "B" | "practice";

export type PracticeList = {
  id: ListId;
  name: string;
  description: string;
  prompts: Prompt[];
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
];

/** Single-word tone drills (ma/ta/la, phrases 34-51) are checked by pitch only, so they need the voice check. */
export function isToneDrill(promptId: string): boolean {
  const n = Number(promptId.replace("native_", ""));
  return n >= 34 && n <= 51;
}

/** ?list=A, ?list=B or ?list=practice in the address preselects a list (for study links). */
export function listFromUrl(): ListId | null {
  const value = new URLSearchParams(window.location.search).get("list")?.toLowerCase();
  if (value === "a") return "A";
  if (value === "b") return "B";
  if (value === "practice") return "practice";
  return null;
}
