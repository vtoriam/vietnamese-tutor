import { ArrowLeft, Info, MapPin } from "lucide-react";
import { Button } from "@/components/ui/button";
import type { ChapterId } from "@/v2/chapters";
import { GUIDE, WORD_PAIRS } from "@/v2/dialects";
import { tr, UI, type Lang } from "@/v2/i18n";
import { LanguageToggle } from "@/v2/LanguageToggle";
import { MAP_BANDS, MAP_CITIES, MAP_VIEWBOX, VIETNAM_PATH } from "@/v2/vietnamMap";

type DialectGuideProps = {
  lang: Lang;
  onLangChange: (lang: Lang) => void;
  onBack: () => void;
  onOpenChapter: (id: ChapterId) => void;
};

const REGIONS = [
  { id: "north", fill: "#BFE5D8", stroke: "#0F6E56", top: MAP_BANDS.northTop, bottom: MAP_BANDS.northBottom },
  { id: "central", fill: "#E7E3D6", stroke: "#8A8678", top: MAP_BANDS.northBottom, bottom: MAP_BANDS.southTop },
  { id: "south", fill: "#F4D9A8", stroke: "#854F0B", top: MAP_BANDS.southTop, bottom: MAP_BANDS.bottom },
] as const;

function VietnamMap({ lang }: { lang: Lang }) {
  const { width, height } = MAP_VIEWBOX;
  const cities = [
    { key: "hanoi", point: MAP_CITIES.hanoi, name: GUIDE.cityHanoi },
    { key: "hue", point: MAP_CITIES.hue, name: GUIDE.cityHue },
    { key: "danang", point: MAP_CITIES.danang, name: GUIDE.cityDaNang },
    { key: "saigon", point: MAP_CITIES.saigon, name: GUIDE.citySaigon },
  ];
  return (
    <svg
      viewBox={`0 0 ${width} ${height}`}
      role="img"
      aria-label={tr(GUIDE.mapLabel, lang)}
      className="mx-auto block h-auto max-h-[520px] w-full"
    >
      <defs>
        {REGIONS.map((region) => (
          <clipPath key={region.id} id={`clip-${region.id}`}>
            <rect x={0} y={region.top} width={width} height={region.bottom - region.top} />
          </clipPath>
        ))}
      </defs>
      {REGIONS.map((region) => (
        <path key={region.id} d={VIETNAM_PATH} fill={region.fill} clipPath={`url(#clip-${region.id})`} />
      ))}
      <path d={VIETNAM_PATH} fill="none" stroke="#141413" strokeWidth={1} strokeLinejoin="round" opacity={0.55} />
      {REGIONS.slice(0, 2).map((region) => (
        <line
          key={region.id}
          x1={0}
          x2={width}
          y1={region.bottom}
          y2={region.bottom}
          stroke="#141413"
          strokeWidth={0.8}
          strokeDasharray="4 4"
          opacity={0.35}
        />
      ))}
      {cities.map((city) => (
        <g key={city.key}>
          <circle cx={city.point.x} cy={city.point.y} r={4.5} fill="#141413" stroke="#fff" strokeWidth={1.5} />
          <text x={city.key === "danang" ? city.point.x - 9 : city.point.x + 9} y={city.point.y + 4.5} textAnchor={city.key === "danang" ? "end" : "start"} fontSize={14} fontWeight={600} fill="#141413" stroke="#FAF9F5" strokeWidth={3} paintOrder="stroke">
            {tr(city.name, lang)}
          </text>
        </g>
      ))}
    </svg>
  );
}

export function DialectGuide({ lang, onLangChange, onBack, onOpenChapter }: DialectGuideProps) {
  const legend = [
    { id: "north", chip: "#BFE5D8", border: "#0F6E56", name: GUIDE.northern, where: GUIDE.northWhere },
    { id: "central", chip: "#E7E3D6", border: "#8A8678", name: GUIDE.central, where: GUIDE.centralWhere },
    { id: "south", chip: "#F4D9A8", border: "#854F0B", name: GUIDE.southern, where: GUIDE.southWhere },
  ];

  return (
    <div className="min-h-screen bg-[#FAF9F5] text-[#141413]">
      <main className="mx-auto flex min-h-screen max-w-md flex-col gap-4 px-5 pb-8 pt-4 md:max-w-5xl md:gap-6 md:px-8 md:pt-8">
        <div className="flex items-center justify-between gap-3">
          <Button variant="outline" size="lg" onClick={onBack} className="min-h-11 bg-white px-3">
            <ArrowLeft aria-hidden /> {tr(UI.backShort, lang)}
          </Button>
          <LanguageToggle lang={lang} onChange={onLangChange} />
        </div>

        <header className="flex flex-col gap-1.5">
          <h1 className="text-[28px] font-semibold leading-tight md:text-4xl">{tr(GUIDE.title, lang)}</h1>
          <p className="text-[15px] leading-snug text-[#444444] md:text-lg">{tr(GUIDE.intro, lang)}</p>
        </header>

        <div className="flex flex-col gap-5 md:grid md:grid-cols-[minmax(260px,340px)_1fr] md:items-start md:gap-8">
          <section className="flex flex-col gap-3 rounded-2xl border border-[#D1D1D1] bg-white p-4 md:sticky md:top-6">
            <VietnamMap lang={lang} />
            <ul className="flex flex-col gap-2">
              {legend.map((item) => (
                <li key={item.id} className="flex items-start gap-2.5 text-sm">
                  <span
                    aria-hidden
                    className="mt-0.5 size-4 shrink-0 rounded"
                    style={{ background: item.chip, border: `1.5px solid ${item.border}` }}
                  />
                  <span>
                    <span className="font-semibold">{tr(item.name, lang)}</span>
                    <span className="text-[#444444]">: {tr(item.where, lang)}</span>
                  </span>
                </li>
              ))}
            </ul>
            <p className="text-[13px] leading-snug text-[#5E5E5E]">{tr(GUIDE.mapNote, lang)}</p>
          </section>

          <div className="flex flex-col gap-5">
            <h2 className="text-lg font-semibold md:text-xl">{tr(GUIDE.compareHeading, lang)}</h2>

            {[
              { label: GUIDE.tonesLabel, north: GUIDE.northTones, central: GUIDE.centralTones, south: GUIDE.southTones },
              { label: GUIDE.soundsLabel, north: GUIDE.northSounds, central: GUIDE.centralSounds, south: GUIDE.southSounds },
            ].map((row) => (
              <section key={row.label.en} className="flex flex-col gap-2" aria-label={tr(row.label, lang)}>
                <h3 className="text-sm font-semibold text-[#444444]">{tr(row.label, lang)}</h3>
                <div className="grid grid-cols-1 gap-2.5 lg:grid-cols-3">
                  <p className="rounded-2xl border-2 border-[#0F6E56] bg-[#E1F5EE]/60 px-3 py-2.5 text-[14px] leading-snug">
                    <span className="mb-0.5 block text-xs font-semibold text-[#04342C]">{tr(GUIDE.northern, lang)}</span>
                    {tr(row.north, lang)}
                  </p>
                  <p className="rounded-2xl border-2 border-[#8A8678] bg-[#E7E3D6]/60 px-3 py-2.5 text-[14px] leading-snug">
                    <span className="mb-0.5 block text-xs font-semibold text-[#2C2C2C]">{tr(GUIDE.central, lang)}</span>
                    {tr(row.central, lang)}
                  </p>
                  <p className="rounded-2xl border-2 border-[#854F0B] bg-[#FAEEDA]/70 px-3 py-2.5 text-[14px] leading-snug">
                    <span className="mb-0.5 block text-xs font-semibold text-[#412402]">{tr(GUIDE.southern, lang)}</span>
                    {tr(row.south, lang)}
                  </p>
                </div>
              </section>
            ))}

            <section className="flex flex-col gap-2 rounded-2xl border border-[#854F0B] bg-[#FAEEDA]/70 px-4 py-3.5" aria-label={tr(GUIDE.continuumHeading, lang)}>
              <h2 className="flex items-center gap-2 text-base font-semibold text-[#412402]">
                <Info aria-hidden className="size-4 shrink-0" />
                {tr(GUIDE.continuumHeading, lang)}
              </h2>
              {GUIDE.continuumPoints.map((point) => (
                <p key={point.en} className="text-[15px] leading-normal text-[#2C2C2C]">{tr(point, lang)}</p>
              ))}
            </section>

            <section className="flex flex-col gap-2" aria-label={tr(GUIDE.wordsLabel, lang)}>
              <h3 className="text-sm font-semibold text-[#444444]">{tr(GUIDE.wordsLabel, lang)}</h3>
              <div className="overflow-hidden rounded-2xl border border-[#D1D1D1] bg-white">
                <div className="grid grid-cols-[1fr_1fr_1fr_1.1fr] gap-2 border-b border-[#D1D1D1] bg-[#F3F1EA] px-3 py-2 text-xs font-semibold text-[#444444]">
                  <span>{tr(GUIDE.northern, lang)}</span>
                  <span>{tr(GUIDE.central, lang)}</span>
                  <span>{tr(GUIDE.southern, lang)}</span>
                  <span />
                </div>
                {WORD_PAIRS.map((pair) => (
                  <div
                    key={pair.north}
                    className="grid grid-cols-[1fr_1fr_1fr_1.1fr] items-center gap-2 border-b border-[#EFEFEF] px-3 py-2.5 last:border-b-0"
                  >
                    <span lang="vi" className="text-[16px] font-semibold text-[#04342C]">{pair.north}</span>
                    <span lang="vi" className="text-[16px] font-semibold text-[#2C2C2C]">{pair.central}</span>
                    <span lang="vi" className="text-[16px] font-semibold text-[#412402]">{pair.south}</span>
                    <span className="text-[13px] text-[#5E5E5E]">{tr(pair.meaning, lang)}</span>
                  </div>
                ))}
              </div>
              <p className="text-[13px] leading-snug text-[#5E5E5E]">{tr(GUIDE.wordsNote, lang)}</p>
            </section>

            <section className="flex flex-col gap-2 rounded-2xl bg-[#E1F5EE]/60 px-4 py-3.5">
              <h2 className="flex items-center gap-2 text-base font-semibold">
                <MapPin aria-hidden className="size-4 text-[#0F6E56]" />
                {tr(GUIDE.chooseHeading, lang)}
              </h2>
              <p className="text-[15px] leading-normal text-[#2C2C2C]">{tr(GUIDE.choose, lang)}</p>
              <div className="mt-1 flex flex-col gap-2 sm:flex-row">
                <Button onClick={() => onOpenChapter("north")} className="h-11 rounded-xl bg-[#0F6E56] px-4 text-white">
                  {tr(GUIDE.openNorth, lang)}
                </Button>
                <Button variant="outline" onClick={() => onOpenChapter("south")} className="h-11 rounded-xl bg-white px-4">
                  {tr(GUIDE.openSouth, lang)}
                </Button>
              </div>
            </section>
          </div>
        </div>
      </main>
    </div>
  );
}
