export type Lang = "en" | "vi" | "zh";

/** A piece of text in each language the v2 preview offers. */
export type Text = Record<Lang, string>;

export const T = (en: string, vi: string, zh: string): Text => ({ en, vi, zh });

// Labels follow the toggle: EN (English), TV (Tiếng Việt), CN (Chinese, simplified).
// `enabled: false` keeps a language visible in the toggle but not selectable. Chinese is closed
// until its text has been checked by a fluent reader; set it to true to open it.
export const LANGS: { id: Lang; label: string; name: string; htmlLang: string; enabled: boolean }[] = [
  { id: "en", label: "EN", name: "English", htmlLang: "en", enabled: true },
  { id: "vi", label: "TV", name: "Tiếng Việt", htmlLang: "vi", enabled: true },
  { id: "zh", label: "CN", name: "中文", htmlLang: "zh-Hans", enabled: false },
];

export function tr(text: Text, lang: Lang): string {
  return text[lang];
}

/** Text that is not part of a chapter: buttons, headings and notices. */
export const UI = {
  menuTitle: T("Xin chào! Pick a chapter", "Xin chào! Hãy chọn một chương", "Xin chào！请选择一个章节"),
  menuSubtitle: T(
    "Hear a native speaker, say it yourself and see how close you got.",
    "Nghe người bản ngữ, tự nói lại và xem bạn nói gần giống đến đâu.",
    "先听母语者朗读，再自己跟读，看看你读得有多接近。",
  ),
  menuFooter: T(
    "Not sure? Start with Northern. You can switch chapters at any time.",
    "Chưa chắc chắn? Hãy bắt đầu với chương Miền Bắc. Bạn có thể đổi chương bất cứ lúc nào.",
    "不确定？先从北方章节开始。你随时可以切换章节。",
  ),
  language: T("Language", "Ngôn ngữ", "语言"),
  back: T("Chapters", "Các chương", "章节"),
  backAria: T("Back to chapters", "Quay lại các chương", "返回章节"),
  greeting: T("Chào bạn! Welcome.", "Chào bạn! Chào mừng bạn.", "Chào bạn！欢迎。"),
  howItWorks: T("Here is how it works", "Cách học như sau", "学习方式"),
  begin: T("Let's begin", "Bắt đầu thôi", "开始吧"),
  lessonsOnTheirWay: T("Lessons are on their way", "Các bài học sắp ra mắt", "课程即将上线"),
  noRush: T(
    "No rush. Stop any time.",
    "Không cần vội. Bạn có thể dừng bất cứ lúc nào.",
    "不着急，随时可以停下。",
  ),
  aboutLink: T("About", "Giới thiệu", "关于"),
  heardIn: T("Heard in:", "Nghe thấy ở:", "常见于："),
  comingSoon: T("Coming soon", "Sắp có", "即将推出"),
  start: T("Start", "Bắt đầu", "开始"),
  photos: T("Photos", "Ảnh", "照片"),
  backShort: T("Back", "Quay lại", "返回"),
  guideLink: T(
    "Northern, Central or Southern? See where you will hear each accent",
    "Giọng Bắc, Trung hay Nam? Xem mỗi giọng được nói ở đâu",
    "北方、中部还是南方？看看各种口音在哪里能听到",
  ),
};

export function photoLabel(index: number, total: number, place: string, lang: Lang): string {
  if (lang === "vi") return `Ảnh ${index}/${total}: ${place}`;
  if (lang === "zh") return `第 ${index}/${total} 张：${place}`;
  return `Photo ${index} of ${total}: ${place}`;
}

const STORAGE_KEY = "v2.lang";

export function loadLang(): Lang {
  try {
    const saved = window.sessionStorage.getItem(STORAGE_KEY);
    const match = LANGS.find((item) => item.id === saved);
    if (match?.enabled) return match.id;
  } catch {
    // Storage can be blocked; fall back to English.
  }
  return "en";
}

export function saveLang(lang: Lang): void {
  try {
    window.sessionStorage.setItem(STORAGE_KEY, lang);
  } catch {
    // The choice then lasts only until the page reloads.
  }
}
