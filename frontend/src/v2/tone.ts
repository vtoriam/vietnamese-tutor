import type { V2Chapter } from "@/v2/chapters";

type Tone = V2Chapter["tagTone"];

/** Colours of the small tag on a chapter: main, early preview, or coming soon. */
export const TAG_CLASSES: Record<Tone, string> = {
  main: "border-[#0F6E56] bg-[#E1F5EE] text-[#04342C]",
  preview: "border-[#854F0B] bg-[#FAEEDA] text-[#412402]",
  soon: "border-[#B8B8B8] bg-[#EFEFEF] text-[#2C2C2C]",
};

export const CARD_BORDER: Record<Tone, string> = {
  main: "border-2 border-[#0F6E56]",
  preview: "border border-[#D1D1D1]",
  soon: "border border-dashed border-[#B8B8B8]",
};
