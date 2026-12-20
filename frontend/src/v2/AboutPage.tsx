import { ArrowLeft, TriangleAlert } from "lucide-react";
import { Button } from "@/components/ui/button";
import { ABOUT } from "@/v2/about";
import { tr, UI, type Lang } from "@/v2/i18n";
import { LanguageToggle } from "@/v2/LanguageToggle";

type AboutPageProps = {
  lang: Lang;
  onLangChange: (lang: Lang) => void;
  onBack: () => void;
};

export function AboutPage({ lang, onLangChange, onBack }: AboutPageProps) {
  return (
    <div className="min-h-screen bg-[#FAF9F5] text-[#141413]">
      <main className="mx-auto flex min-h-screen max-w-md flex-col gap-5 px-5 pb-10 pt-4 md:max-w-2xl md:gap-6 md:px-8 md:pt-8">
        <div className="flex items-center justify-between gap-3">
          <Button variant="outline" size="lg" onClick={onBack} className="min-h-11 bg-white px-3">
            <ArrowLeft aria-hidden /> {tr(UI.backShort, lang)}
          </Button>
          <LanguageToggle lang={lang} onChange={onLangChange} />
        </div>

        {/* Always English and never translated: it is for the developers, not the learners. */}
        <div role="note" className="flex items-start gap-3 rounded-2xl border-2 border-[#B3261E] bg-[#FDECEA] px-4 py-3.5 text-[#410E0B]">
          <TriangleAlert aria-hidden className="mt-0.5 size-5 shrink-0" />
          <p lang="en" className="text-[15px] font-semibold leading-snug">{ABOUT.devNote}</p>
        </div>

        <h1 className="text-[28px] font-semibold leading-tight md:text-4xl">{tr(ABOUT.title, lang)}</h1>

        {ABOUT.sections.map((section) => (
          <section key={section.heading.en} className="flex flex-col gap-1.5">
            <h2 className="text-lg font-semibold">{tr(section.heading, lang)}</h2>
            <p className="text-[15px] leading-relaxed text-[#2C2C2C] md:text-base">{tr(section.body, lang)}</p>
          </section>
        ))}
      </main>
    </div>
  );
}
