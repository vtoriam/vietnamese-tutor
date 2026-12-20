import { useEffect, useState } from "react";
import { AboutPage } from "@/v2/AboutPage";
import { ChapterIntro } from "@/v2/ChapterIntro";
import { ChapterMenu } from "@/v2/ChapterMenu";
import { DialectGuide } from "@/v2/DialectGuide";
import { findChapter, V2_CHAPTERS, type V2Chapter } from "@/v2/chapters";
import { V2_START_CHAPTER } from "@/v2/flag";
import { LANGS, loadLang, saveLang, type Lang } from "@/v2/i18n";

/**
 * v2 preview: the chapter menu and the intro page for each chapter.
 * It has no link into the v1 practice flow yet. A lesson only becomes a working button once
 * its `enabled` flag is switched on in chapters.ts.
 */
export function V2App() {
  const [lang, setLang] = useState<Lang>(loadLang);
  const [chapter, setChapter] = useState<V2Chapter | undefined>(() => findChapter(V2_START_CHAPTER));
  // ?v2=dialects opens the accent guide (the map of Northern and Southern accents).
  const [showGuide, setShowGuide] = useState(V2_START_CHAPTER === "dialects");

  // ?v2=about opens the About page.
  const [showAbout, setShowAbout] = useState(V2_START_CHAPTER === "about");

  const changeLang = (next: Lang) => {
    setLang(next);
    saveLang(next);
  };

  useEffect(() => {
    document.documentElement.lang = LANGS.find((item) => item.id === lang)?.htmlLang ?? "en";
  }, [lang]);

  if (showAbout) {
    return <AboutPage lang={lang} onLangChange={changeLang} onBack={() => setShowAbout(false)} />;
  }

  if (showGuide) {
    return (
      <DialectGuide
        lang={lang}
        onLangChange={changeLang}
        onBack={() => setShowGuide(false)}
        onOpenChapter={(id) => {
          setChapter(findChapter(id));
          setShowGuide(false);
        }}
      />
    );
  }

  if (chapter) {
    return <ChapterIntro chapter={chapter} onBack={() => setChapter(undefined)} lang={lang} onLangChange={changeLang} />;
  }
  return <ChapterMenu chapters={V2_CHAPTERS} onOpen={setChapter} lang={lang} onLangChange={changeLang} onOpenGuide={() => setShowGuide(true)} onOpenAbout={() => setShowAbout(true)} />;
}
