import { Info, MapPin } from "lucide-react";
import type { V2Chapter } from "@/v2/chapters";

type ChapterMenuProps = {
  chapters: V2Chapter[];
  onOpen: (chapter: V2Chapter) => void;
};

export function ChapterMenu({ chapters, onOpen }: ChapterMenuProps) {
  return (
    <div className="min-h-screen bg-[#FAF9F5] text-[#141413]">
      <main className="mx-auto flex min-h-screen max-w-md flex-col gap-4 px-5 pb-6 pt-6 md:max-w-4xl md:gap-6 md:px-8 md:pb-10 md:pt-14">
        <header className="flex flex-col gap-1.5 md:items-center md:text-center">
          <h1 className="text-[28px] font-semibold leading-tight md:text-4xl">Xin chào! Pick a chapter</h1>
          <p className="text-[15px] leading-snug text-[#444444] md:text-lg">
            Hear a native speaker, say it yourself and see how close you got.
          </p>
        </header>

        <div className="flex flex-col gap-4 md:grid md:grid-cols-2 md:items-stretch md:gap-6">
          {chapters.map((chapter) => (
            <button
              key={chapter.id}
              type="button"
              onClick={() => onOpen(chapter)}
              className={`flex items-stretch overflow-hidden rounded-2xl bg-white text-left outline-none transition-shadow hover:shadow-md focus-visible:ring-3 focus-visible:ring-ring/50 md:flex-col ${
                chapter.tagTone === "main" ? "border-2 border-[#0F6E56]" : "border border-[#D1D1D1]"
              }`}
            >
              <span className="relative flex shrink-0 md:block md:w-full">
                <img
                  src={chapter.photos[0].src}
                  alt={chapter.photos[0].alt}
                  className="size-[120px] min-h-[120px] object-cover md:aspect-[4/3] md:h-auto md:w-full"
                  style={{ objectPosition: chapter.photos[0].thumbPosition }}
                />
                <span className="absolute left-1.5 top-1.5 flex items-center gap-1 rounded-full bg-black/35 px-2 py-0.5 text-[11px] text-white backdrop-blur-sm md:left-3 md:top-3 md:px-2.5 md:py-1 md:text-xs">
                  <MapPin aria-hidden className="hidden size-3 md:block" />
                  {chapter.city}
                </span>
              </span>
              <span className="flex min-w-0 flex-col items-start gap-1.5 px-3.5 py-3 md:gap-2 md:px-5 md:py-4">
                <span className="text-[19px] font-semibold md:text-2xl">{chapter.menuTitle}</span>
                <span
                  className={`rounded-full border px-2.5 py-0.5 text-xs ${
                    chapter.tagTone === "main"
                      ? "border-[#0F6E56] bg-[#E1F5EE] text-[#04342C]"
                      : "border-[#854F0B] bg-[#FAEEDA] text-[#412402]"
                  }`}
                >
                  {chapter.tag}
                </span>
                <span className="text-sm leading-snug text-[#444444] md:text-base">{chapter.menuSummary}</span>
                <span className="text-[13px] leading-snug text-[#5E5E5E] md:text-sm">{chapter.scoringNote}</span>
                {chapter.buildsOn && (
                  <span className="flex items-start gap-1.5 rounded-lg border border-[#854F0B] bg-[#FAEEDA] px-2.5 py-1.5 text-[13px] leading-snug text-[#412402]">
                    <Info aria-hidden className="mt-0.5 size-3.5 shrink-0" />
                    {chapter.buildsOn}
                  </span>
                )}
              </span>
            </button>
          ))}
        </div>

        <p className="mt-auto text-center text-[13px] leading-normal text-[#5E5E5E] md:mt-4">
          Not sure? Start with Northern. You can switch chapters at any time.
        </p>
      </main>
    </div>
  );
}
