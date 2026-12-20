import { ArrowLeft, Headphones, Info, MapPin, MessagesSquare, Mic } from "lucide-react";
import { useState } from "react";
import { Button } from "@/components/ui/button";
import type { V2Chapter, V2Lesson } from "@/v2/chapters";

// One icon per bullet: listen, say it, use it.
const BULLET_ICONS = [Headphones, Mic, MessagesSquare];

type ChapterIntroProps = {
  chapter: V2Chapter;
  onBack: () => void;
};

function LessonButton({ lesson, number }: { lesson: V2Lesson; number: number }) {
  const body = (
    <>
      <span
        aria-hidden
        className="flex size-8 shrink-0 items-center justify-center rounded-full bg-[#E1F5EE] text-sm font-semibold text-[#04342C]"
      >
        {number}
      </span>
      <span className="flex min-w-0 flex-1 flex-col items-start text-left">
        <span className="text-[15px] font-semibold">{lesson.title}</span>
        <span className="text-[13px] font-normal leading-snug text-[#5E5E5E]">{lesson.description}</span>
      </span>
      <span className="shrink-0 text-xs font-normal text-[#5E5E5E]">
        {lesson.enabled ? "Start" : "Coming soon"}
      </span>
    </>
  );

  const shared =
    "flex min-h-16 w-full items-center gap-3 rounded-2xl border border-[#D1D1D1] bg-white px-3.5 py-2 shadow-sm";

  if (!lesson.enabled) {
    return (
      <Button variant="outline" disabled aria-label={`${lesson.title}, coming soon`} className={`${shared} h-auto whitespace-normal`}>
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
function groupLessons(lessons: V2Lesson[]): { name: string; items: V2Lesson[] }[] {
  const groups: { name: string; items: V2Lesson[] }[] = [];
  for (const lesson of lessons) {
    const last = groups[groups.length - 1];
    if (last && last.name === lesson.group) last.items.push(lesson);
    else groups.push({ name: lesson.group, items: [lesson] });
  }
  return groups;
}

export function ChapterIntro({ chapter, onBack }: ChapterIntroProps) {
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
            alt={photo.alt}
            className="block h-[420px] w-full object-cover md:h-full"
            style={{ objectPosition: photo.heroPosition }}
          />
          <span
            className="absolute left-3 top-3 flex items-center gap-1.5 rounded-full bg-black/35 px-3 py-1.5 text-sm text-white backdrop-blur-sm"
            aria-live="polite"
          >
            <MapPin aria-hidden className="size-4" />
            {photo.place}
          </span>
          {chapter.photos.length > 1 && (
            <div className="absolute inset-x-0 bottom-0 flex justify-end bg-gradient-to-t from-black/50 to-transparent px-3 pb-1 pt-8 text-white">
              <span className="flex" role="group" aria-label="Photos">
                {chapter.photos.map((item, index) => (
                  <button
                    key={item.src}
                    type="button"
                    onClick={() => setPhotoIndex(index)}
                    aria-label={`Photo ${index + 1} of ${chapter.photos.length}: ${item.place}`}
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
            aria-label="Back to chapters"
          >
            <ArrowLeft aria-hidden /> Chapters
          </Button>
        </div>

        <div className="flex flex-1 flex-col gap-3.5 px-5 pb-5 pt-5 md:gap-4 md:px-10 md:py-12">
          <span
            className={`self-start rounded-full border px-2.5 py-0.5 text-xs ${
              chapter.tagTone === "main"
                ? "border-[#0F6E56] bg-[#E1F5EE] text-[#04342C]"
                : "border-[#854F0B] bg-[#FAEEDA] text-[#412402]"
            }`}
          >
            {chapter.tag}
          </span>
          <p className="-mb-1 text-base font-medium text-[#0F6E56] md:text-lg">Chào bạn! Welcome.</p>
          <h1 className="text-[30px] font-semibold leading-tight md:text-4xl">{chapter.introTitle}</h1>
          <p className="text-base leading-normal text-[#444444] md:text-lg">{chapter.introText}</p>
          {chapter.tagTone === "preview" && (
            <p className="rounded-xl border border-[#854F0B] bg-[#FAEEDA] px-3 py-2 text-[13px] leading-snug text-[#412402] md:text-sm">
              {chapter.scoringNote}
            </p>
          )}
          {chapter.buildsOn && (
            <p
              role="note"
              className="flex items-start gap-2 rounded-xl border border-[#854F0B] bg-[#FAEEDA] px-3 py-2 text-[13px] font-semibold leading-snug text-[#412402] md:text-sm"
            >
              <Info aria-hidden className="mt-0.5 size-4 shrink-0" />
              {chapter.buildsOn}
            </p>
          )}
          <div className="flex flex-col gap-1.5">
            <h2 className="text-sm font-semibold text-[#444444]">Here is how it works</h2>
            <ul className="flex flex-col gap-2 text-[15px] md:text-base">
              {chapter.bullets.map((bullet, index) => {
                const Icon = BULLET_ICONS[index % BULLET_ICONS.length];
                return (
                  <li key={bullet} className="flex items-center gap-3 rounded-2xl bg-[#E1F5EE]/60 px-3 py-2.5">
                    <span aria-hidden className="flex size-9 shrink-0 items-center justify-center rounded-full bg-[#E1F5EE] text-[#0F6E56]">
                      <Icon className="size-[18px]" />
                    </span>
                    {bullet}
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
              Let&apos;s begin
            </a>
          ) : (
            <Button disabled className="h-[52px] rounded-2xl bg-[#0F6E56] text-base font-semibold text-white md:self-start md:px-10">
              Lessons are on their way
            </Button>
          )}
          <p className="-mt-1 text-center text-[13px] text-[#5E5E5E] md:text-left">No rush. Stop any time.</p>

          {groups.map((group) => (
            <section key={group.name} className="mt-2 flex flex-col gap-2" aria-label={group.name}>
              <h2 className="text-sm font-semibold text-[#444444]">{group.name}</h2>
              <div className="flex flex-col gap-2 lg:grid lg:grid-cols-2">
                {group.items.map((lesson) => (
                  <LessonButton key={lesson.id} lesson={lesson} number={chapter.lessons.indexOf(lesson) + 1} />
                ))}
              </div>
            </section>
          ))}
        </div>
      </main>
    </div>
  );
}
