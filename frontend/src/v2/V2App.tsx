import { useState } from "react";
import { ChapterIntro } from "@/v2/ChapterIntro";
import { ChapterMenu } from "@/v2/ChapterMenu";
import { findChapter, V2_CHAPTERS, type V2Chapter } from "@/v2/chapters";
import { V2_START_CHAPTER } from "@/v2/flag";

/**
 * v2 preview: the chapter menu and the intro page for each chapter.
 * It has no link into the v1 practice flow yet. A lesson only becomes a working button once
 * its `enabled` flag is switched on in chapters.ts.
 */
export function V2App() {
  const [chapter, setChapter] = useState<V2Chapter | undefined>(() => findChapter(V2_START_CHAPTER));

  if (chapter) {
    return <ChapterIntro chapter={chapter} onBack={() => setChapter(undefined)} />;
  }
  return <ChapterMenu chapters={V2_CHAPTERS} onOpen={setChapter} />;
}
