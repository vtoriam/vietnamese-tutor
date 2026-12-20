import { ArrowLeft, Headphones, Info, MapPin, MessagesSquare, Mic } from "lucide-react";
import { useState } from "react";
import { Button } from "@/components/ui/button";
import type { V2Chapter, V2Lesson } from "@/v2/chapters";
import { photoLabel, tr, UI, type Lang } from "@/v2/i18n";
import { LanguageToggle } from "@/v2/LanguageToggle";

// One icon per bullet: listen, say it, use it.
const BULLET_ICONS = [Headphones, Mic, MessagesSquare];

type ChapterIntroProps = {
  chapter: V2Chapter;
  onBack: () => void;
  lang: Lang;
  onLangChange: (lang: Lang) => void;
};

function LessonButton({ lesson, number, lang }: { lesson: V2Lesson; number: number; lang: Lang }) {
  const body = (
    <>
      <span
        aria-hidden
        className="flex size-8 shrink-0 items-center justify-center rounded-full bg-[#E1F5EE] text-sm font-semibold text-[#04342C]"
      >
        {number}
      </span>
      <span className="flex min-w-0 flex-1 flex-col items-start text-left">
        <span className="text-[15px] font-semibold">{tr(lesson.title, lang)}</span>
        <span className="text-[13px] font-normal leading-snug text-[#5E5E5E]">{tr(lesson.description, lang)}</span>
      </span>
      <span className="shrink-0 text-xs font-normal text-[#5E5E5E]">
        {lesson.enabled ? tr(UI.start, lang) : tr(UI.comingSoon, lang)}
      </span>
    </>
  );

  const shared =
    "flex min-h-16 w-full items-center gap-3 rounded-2xl border border-[#D1D1D1] bg-white px-3.5 py-2 shadow-sm";

  if (!lesson.enabled) {
    return (
      <Button variant="outline" disabled aria-label={`${tr(lesson.title, lang)}, ${tr(UI.comingSoon, lang)}`} className={`${shared} h-auto whitespace-normal`}>
        {body}
      </Button>
    );
  }
  return (
    <a href={lesson.href ?? "#"} className={`${shared} border-[#0F6E56] hover:bg-[#E1F5EE]`}>
      {body}
    </a>
  );
}

/** Lessons in their original order, split wherever the group name changes. */
function groupLessons(lessons: V2Lesson[]): { name: V2Lesson["group"]; items: V2Lesson[] }[] {
  const groups: { name: V2Lesson["group"]; items: V2Lesson[] }[] = [];
  for (const lesson of lessons) {
    const last = groups[groups.length - 1];
    if (last && last.name.en === lesson.group.en) last.items.push(lesson);
    else groups.push({ name: lesson.group, items: [lesson] });
  }
  return groups;
}

export function ChapterIntro({ chapter, onBack, lang, onLangChange }: ChapterIntroProps) {
  const firstOpen = chapter.lessons.find((lesson) => lesson.enabled);
  const groups = groupLessons(chapter.lessons);
  const [photoIndex, setPhotoIndex] = useState(0);
  const photo = chapter.photos[photoIndex] ?? chapter.photos[0];

  return (
    <div className="min-h-screen bg-[#FAF9F5] text-[#141413]">
      <main className="mx-auto flex min-h-screen max-w-md flex-col md:grid md:max-w-6xl md:grid-cols-[2fr_3fr]">
        <div className="relative md:sticky md:top-0 md:h-screen">
          <img
            src={photo.src}
            alt={tr(photo.alt, lang)}
            className="block h-[420px] w-full object-cover md:h-full"
            style={{ objectPosition: photo.heroPosition }}
          />
          <span
            className="absolute left-3 top-3 flex items-center gap-1.5 rounded-full bg-black/35 px-3 py-1.5 text-sm text-white backdrop-blur-sm"
            aria-live="polite"
          >
            <MapPin aria-hidden className="size-4" />
            {tr(photo.place, lang)}
          </span>
          {chapter.photos.length > 1 && (
            <div className="absolute inset-x-0 bottom-0 flex justify-end bg-gradient-to-t from-black/50 to-transparent px-3 pb-1 pt-8 text-white">
              <span className="flex" role="group" aria-label={tr(UI.photos, lang)}>
                {chapter.photos.map((item, index) => (
                  <button
                    key={item.src}
                    type="button"
                    onClick={() => setPhotoIndex(index)}
                    aria-label={photoLabel(index + 1, chapter.photos.length, tr(item.place, lang), lang)}
                    aria-current={index === photoIndex}
                    className="flex size-11 items-center justify-center"
                  >
                    <span className={`size-2.5 rounded-full ${index === photoIndex ? "bg-white" : "bg-white/50"}`} />
                  </button>
                ))}
              </span>
            </div>
          )}
          <Button
            variant="outline"
            size="lg"
            onClick={onBack}
            className="absolute right-3 top-3 min-h-11 bg-white/90 px-3"
            aria-label={tr(UI.backAria, lang)}
          >
            <ArrowLeft aria-hidden /> {tr(UI.back, lang)}
          </Button>
        </div>

        <div className="flex flex-1 flex-col gap-3.5 px-5 pb-5 pt-5 md:gap-4 md:px-10 md:py-12">
          <div className="flex items-center justify-between gap-3">
            <span
              className={`rounded-full border px-2.5 py-0.5 text-xs ${
                chapter.tagTone === "main"
                  ? "border-[#0F6E56] bg-[#E1F5EE] text-[#04342C]"
                  : "border-[#854F0B] bg-[#FAEEDA] text-[#412402]"
              }`}
            >
              {tr(chapter.tag, lang)}
            </span>
            <LanguageToggle lang={lang} onChange={onLangChange} />
          </div>
          <p className="-mb-1 text-base font-medium text-[#0F6E56] md:text-lg">{tr(UI.greeting, lang)}</p>
          <h1 className="text-[30px] font-semibold leading-tight md:text-4xl">{tr(chapter.introTitle, lang)}</h1>
          <p className="text-base leading-normal text-[#444444] md:text-lg">{tr(chapter.introText, lang)}</p>
          {chapter.tagTone === "preview" && (
            <p className="rounded-xl border border-[#854F0B] bg-[#FAEEDA] px-3 py-2 text-[13px] leading-snug text-[#412402] md:text-sm">
              {tr(chapter.scoringNote, lang)}
            </p>
          )}
          {chapter.buildsOn && (
            <p
              role="note"
              className="flex items-start gap-2 rounded-xl border border-[#854F0B] bg-[#FAEEDA] px-3 py-2 text-[13px] font-semibold leading-snug text-[#412402] md:text-sm"
            >
              <Info aria-hidden className="mt-0.5 size-4 shrink-0" />
              {tr(chapter.buildsOn, lang)}
            </p>
          )}
          <div className="flex flex-col gap-1.5">
            <h2 className="text-sm font-semibold text-[#444444]">{tr(UI.howItWorks, lang)}</h2>
            <ul className="flex flex-col gap-2 text-[15px] md:text-base">
              {chapter.bullets.map((bullet, index) => {
                const Icon = BULLET_ICONS[index % BULLET_ICONS.length];
                return (
                  <li key={bullet.en} className="flex items-center gap-3 rounded-2xl bg-[#E1F5EE]/60 px-3 py-2.5">
                    <span aria-hidden className="flex size-9 shrink-0 items-center justify-center rounded-full bg-[#E1F5EE] text-[#0F6E56]">
                      <Icon className="size-[18px]" />
                    </span>
                    {tr(bullet, lang)}
                  </li>
                );
              })}
            </ul>
          </div>

          {firstOpen ? (
            <a
              href={firstOpen.href ?? "#"}
              className="flex min-h-[52px] items-center justify-center rounded-2xl bg-[#0F6E56] text-base font-semibold text-white md:self-start md:px-10"
            >
              {tr(UI.begin, lang)}
            </a>
          ) : (
            <Button disabled className="h-[52px] rounded-2xl bg-[#0F6E56] text-base font-semibold text-white md:self-start md:px-10">
              {tr(UI.lessonsOnTheirWay, lang)}
            </Button>
          )}
          <p className="-mt-1 text-center text-[13px] text-[#5E5E5E] md:text-left">{tr(UI.noRush, lang)}</p>

          {groups.map((group) => (
            <section key={group.name.en} className="mt-2 flex flex-col gap-2" aria-label={tr(group.name, lang)}>
              <h2 className="text-sm font-semibold text-[#444444]">{tr(group.name, lang)}</h2>
              <div className="flex flex-col gap-2 lg:grid lg:grid-cols-2">
                {group.items.map((lesson) => (
                  <LessonButton key={lesson.id} lesson={lesson} number={chapter.lessons.indexOf(lesson) + 1} lang={lang} />
                ))}
              </div>
            </section>
          ))}
        </div>
      </main>
    </div>
  );
}
