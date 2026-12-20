import { LANGS, tr, UI, type Lang } from "@/v2/i18n";

type LanguageToggleProps = {
  lang: Lang;
  onChange: (lang: Lang) => void;
};

/** EN | TV | CN: English, Tiếng Việt, Chinese. */
export function LanguageToggle({ lang, onChange }: LanguageToggleProps) {
  return (
    <div
      role="group"
      aria-label={tr(UI.language, lang)}
      className="inline-flex shrink-0 rounded-full border border-[#B8B8B8] bg-white p-0.5"
    >
      {LANGS.map((item) => {
        const on = item.id === lang;
        return (
          <button
            key={item.id}
            type="button"
            lang={item.htmlLang}
            aria-pressed={on}
            aria-label={item.name}
            title={item.name}
            onClick={() => onChange(item.id)}
            className={`min-h-9 min-w-11 rounded-full px-3 text-sm font-semibold outline-none focus-visible:ring-3 focus-visible:ring-ring/50 ${
              on ? "bg-[#0F6E56] text-white" : "text-[#444444] hover:bg-[#F3F1EA]"
            }`}
          >
            {item.label}
          </button>
        );
      })}
    </div>
  );
}
