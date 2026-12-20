import { ChevronRight, Info, MapPin } from "lucide-react";
import type { V2Chapter } from "@/v2/chapters";
import { tr, UI, type Lang } from "@/v2/i18n";
import { LanguageToggle } from "@/v2/LanguageToggle";
import { CARD_BORDER, TAG_CLASSES } from "@/v2/tone";

type ChapterMenuProps = {
  chapters: V2Chapter[];
  onOpen: (chapter: V2Chapter) => void;
  lang: Lang;
  onLangChange: (lang: Lang) => void;
  onOpenGuide: () => void;
  onOpenAbout: () => void;
};

function CardBody({ chapter, lang }: { chapter: V2Chapter; lang: Lang }) {
  const photo = chapter.photos[0];
  const soon = chapter.comingSoon;
  return (
    <>
      <span className="relative flex shrink-0 md:block md:w-full">
        <img
          src={photo.src}
          alt={tr(photo.alt, lang)}
          className={`size-[120px] min-h-[120px] object-cover md:aspect-[4/3] md:h-auto md:w-full ${soon ? "opacity-80 saturate-75" : ""}`}
          style={{ objectPosition: photo.thumbPosition }}
        />
        <span className="absolute left-1.5 top-1.5 flex items-center gap-1 rounded-full bg-black/35 px-2 py-0.5 text-[11px] text-white backdrop-blur-sm md:left-3 md:top-3 md:px-2.5 md:py-1 md:text-xs">
          <MapPin aria-hidden className="hidden size-3 md:block" />
          {tr(chapter.city, lang)}
        </span>
      </span>
      <span className="flex min-w-0 flex-col items-start gap-1.5 px-3.5 py-3 md:gap-2 md:px-5 md:py-4">
        <span className="text-[19px] font-semibold md:text-2xl">{tr(chapter.menuTitle, lang)}</span>
        <span className={`rounded-full border px-2.5 py-0.5 text-xs ${TAG_CLASSES[chapter.tagTone]}`}>
          {tr(chapter.tag, lang)}
        </span>
        <span className="text-sm leading-snug text-[#444444] md:text-base">{tr(chapter.menuSummary, lang)}</span>
        <span className="flex items-start gap-1.5 text-[13px] leading-snug text-[#2C2C2C] md:text-sm">
          <MapPin aria-hidden className="mt-0.5 size-3.5 shrink-0 text-[#0F6E56]" />
          <span>
            <span className="font-semibold">{tr(UI.heardIn, lang)}</span> {tr(chapter.heardIn, lang)}
          </span>
        </span>
        <span className="text-[13px] leading-snug text-[#5E5E5E] md:text-sm">{tr(chapter.scoringNote, lang)}</span>
        {chapter.buildsOn && (
          <span className="flex items-start gap-1.5 rounded-lg border border-[#854F0B] bg-[#FAEEDA] px-2.5 py-1.5 text-[13px] leading-snug text-[#412402]">
            <Info aria-hidden className="mt-0.5 size-3.5 shrink-0" />
            {tr(chapter.buildsOn, lang)}
          </span>
        )}
      </span>
    </>
  );
}

export function ChapterMenu({ chapters, onOpen, lang, onLangChange, onOpenGuide, onOpenAbout }: ChapterMenuProps) {
  return (
    <div className="min-h-screen bg-[#FAF9F5] text-[#141413]">
      <main className="mx-auto flex min-h-screen max-w-md flex-col gap-4 px-5 pb-6 pt-4 md:max-w-6xl md:gap-6 md:px-8 md:pb-10 md:pt-8">
        <div className="flex justify-end">
          <LanguageToggle lang={lang} onChange={onLangChange} />
        </div>

        <header className="flex flex-col gap-1.5 md:items-center md:text-center">
          <h1 className="text-[28px] font-semibold leading-tight md:text-4xl">{tr(UI.menuTitle, lang)}</h1>
          <p className="text-[15px] leading-snug text-[#444444] md:text-lg">{tr(UI.menuSubtitle, lang)}</p>
        </header>

        <div className="flex flex-col gap-4 md:grid md:grid-cols-3 md:items-stretch md:gap-6">
          {chapters.map((chapter) =>
            chapter.comingSoon ? (
              <div
                key={chapter.id}
                role="group"
                aria-disabled="true"
                className={`flex items-stretch overflow-hidden rounded-2xl bg-white/70 text-left md:flex-col ${CARD_BORDER[chapter.tagTone]}`}
              >
                <CardBody chapter={chapter} lang={lang} />
              </div>
            ) : (
              <button
                key={chapter.id}
                type="button"
                onClick={() => onOpen(chapter)}
                className={`flex items-stretch overflow-hidden rounded-2xl bg-white text-left outline-none transition-shadow hover:shadow-md focus-visible:ring-3 focus-visible:ring-ring/50 md:flex-col ${CARD_BORDER[chapter.tagTone]}`}
              >
                <CardBody chapter={chapter} lang={lang} />
              </button>
            ),
          )}
        </div>

        <button
          type="button"
          onClick={onOpenGuide}
          className="flex min-h-14 items-center justify-between gap-3 rounded-2xl border border-[#D1D1D1] bg-white px-4 py-3 text-left text-[15px] font-semibold outline-none hover:shadow-md focus-visible:ring-3 focus-visible:ring-ring/50"
        >
          <span className="flex items-center gap-2.5">
            <MapPin aria-hidden className="size-5 shrink-0 text-[#0F6E56]" />
            {tr(UI.guideLink, lang)}
          </span>
          <ChevronRight aria-hidden className="size-5 shrink-0 text-[#5E5E5E]" />
        </button>

        <div className="mt-auto flex flex-col items-center gap-1 md:mt-4">
          <p className="text-center text-[13px] leading-normal text-[#5E5E5E]">{tr(UI.menuFooter, lang)}</p>
          <button
            type="button"
            onClick={onOpenAbout}
            className="min-h-11 rounded-lg px-3 text-[14px] font-semibold text-[#0F6E56] underline underline-offset-2 outline-none focus-visible:ring-3 focus-visible:ring-ring/50"
          >
            {tr(UI.aboutLink, lang)}
          </button>
        </div>
      </main>
    </div>
  );
}
