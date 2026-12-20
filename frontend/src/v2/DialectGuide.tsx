import { useState } from "react";
import { ArrowLeft, Info, MapPin } from "lucide-react";
import { Button } from "@/components/ui/button";
import type { ChapterId } from "@/v2/chapters";
import { GUIDE, SUB_REGIONS, WORD_PAIRS } from "@/v2/dialects";
import { tr, UI, type Lang } from "@/v2/i18n";
import { LanguageToggle } from "@/v2/LanguageToggle";
import { MAP_BANDS, MAP_CITIES, MAP_VIEWBOX, mapY, VIETNAM_PATH } from "@/v2/vietnamMap";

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

/**
 * Smaller groups, cut by latitude like the three main bands. The cuts are rough:
 * about 20.0, 18.1 (Đèo Ngang), 16.2 (Hải Vân pass), 11.5 and 10.6 degrees north.
 * Northern's own groups sit side by side, so they cannot be shown as bands.
 */
const DETAIL_BANDS = [
  { id: "north", fill: "#BFE5D8", top: MAP_BANDS.northTop, bottom: MAP_BANDS.northBottom, name: GUIDE.northern },
  { id: "north-central", fill: "#E7E3D6", top: MAP_BANDS.northBottom, bottom: mapY(18.1), name: SUB_REGIONS[1].parts[0].name },
  { id: "mid-central", fill: "#D6CEB0", top: mapY(18.1), bottom: mapY(16.2), name: SUB_REGIONS[1].parts[1].name },
  { id: "south-central", fill: "#C4B98F", top: mapY(16.2), bottom: MAP_BANDS.southTop, name: SUB_REGIONS[1].parts[2].name },
  { id: "southeast", fill: "#F4D9A8", top: MAP_BANDS.southTop, bottom: mapY(10.6), name: SUB_REGIONS[2].parts[0].name },
  { id: "mekong", fill: "#EBB968", top: mapY(10.6), bottom: MAP_BANDS.bottom, name: SUB_REGIONS[2].parts[1].name },
] as const;

function VietnamMap({ lang, detail }: { lang: Lang; detail: boolean }) {
  const bands = detail ? DETAIL_BANDS : REGIONS;
  const { width, height } = MAP_VIEWBOX;
  // major cities get a bigger dot and label; side is which way the label sits so it stays on the map.
  const cities = [
    { key: "hanoi", point: MAP_CITIES.hanoi, name: GUIDE.cityHanoi, major: true, side: "left" },
    { key: "sapa", point: MAP_CITIES.sapa, name: GUIDE.citySaPa, major: false, side: "right" },
    { key: "haiphong", point: MAP_CITIES.haiphong, name: GUIDE.cityHaiPhong, major: false, side: "right" },
    { key: "thanhhoa", point: MAP_CITIES.thanhhoa, name: GUIDE.cityThanhHoa, major: false, side: "right" },
    { key: "vinh", point: MAP_CITIES.vinh, name: GUIDE.cityVinh, major: false, side: "right" },
    { key: "hue", point: MAP_CITIES.hue, name: GUIDE.cityHue, major: true, side: "right" },
    { key: "danang", point: MAP_CITIES.danang, name: GUIDE.cityDaNang, major: false, side: "left" },
    { key: "quynhon", point: MAP_CITIES.quynhon, name: GUIDE.cityQuyNhon, major: false, side: "left" },
    { key: "nhatrang", point: MAP_CITIES.nhatrang, name: GUIDE.cityNhaTrang, major: false, side: "left" },
    { key: "dalat", point: MAP_CITIES.dalat, name: GUIDE.cityDaLat, major: false, side: "left" },
    { key: "saigon", point: MAP_CITIES.saigon, name: GUIDE.citySaigon, major: true, side: "right" },
    { key: "vungtau", point: MAP_CITIES.vungtau, name: GUIDE.cityVungTau, major: false, side: "right" },
    { key: "cantho", point: MAP_CITIES.cantho, name: GUIDE.cityCanTho, major: false, side: "right" },
    { key: "camau", point: MAP_CITIES.camau, name: GUIDE.cityCaMau, major: false, side: "right" },
    { key: "phuquoc", point: MAP_CITIES.phuquoc, name: GUIDE.cityPhuQuoc, major: false, side: "left" },
  ] as const;

  return (
    <svg
      viewBox={`0 0 ${width} ${height}`}
      role="img"
      aria-label={tr(GUIDE.mapLabel, lang)}
      className="mx-auto block h-auto max-h-[520px] w-full"
    >
      <defs>
        {bands.map((region) => (
          <clipPath key={region.id} id={`clip-${region.id}`}>
            <rect x={0} y={region.top} width={width} height={region.bottom - region.top} />
          </clipPath>
        ))}
      </defs>
      {bands.map((region) => (
        <path key={region.id} d={VIETNAM_PATH} fill={region.fill} clipPath={`url(#clip-${region.id})`} />
      ))}
      <path d={VIETNAM_PATH} fill="none" stroke="#141413" strokeWidth={1} strokeLinejoin="round" opacity={0.55} />
      {bands.slice(0, -1).map((region) => (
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
      {detail &&
        DETAIL_BANDS.slice(1).map((band) => (
          <g key={band.id}>
            <rect x={6} y={(band.top + band.bottom) / 2 - 7} width={10} height={10} rx={2} fill={band.fill} stroke="#141413" strokeWidth={0.8} />
            <text x={21} y={(band.top + band.bottom) / 2 + 2} fontSize={11.5} fontWeight={600} fill="#141413" stroke="#FAF9F5" strokeWidth={3} paintOrder="stroke">
              {tr(band.name, lang)}
            </text>
          </g>
        ))}
      {cities.map((city) => {
        const left = city.side === "left";
        return (
          <g key={city.key}>
            <circle
              cx={city.point.x}
              cy={city.point.y}
              r={city.major ? 4.5 : 3}
              fill="#141413"
              stroke="#fff"
              strokeWidth={city.major ? 1.5 : 1}
            />
            <text
              x={city.point.x + (left ? -8 : 8)}
              y={city.point.y + 4}
              textAnchor={left ? "end" : "start"}
              fontSize={city.major ? 14 : 11.5}
              fontWeight={city.major ? 600 : 500}
              fill="#141413"
              stroke="#FAF9F5"
              strokeWidth={3}
              paintOrder="stroke"
            >
              {tr(city.name, lang)}
            </text>
          </g>
        );
      })}
    </svg>
  );
}

export function DialectGuide({ lang, onLangChange, onBack, onOpenChapter }: DialectGuideProps) {
  const [detail, setDetail] = useState(false);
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
            <button
              type="button"
              role="switch"
              aria-checked={detail}
              onClick={() => setDetail((on) => !on)}
              className="flex min-h-11 items-center justify-between gap-3 rounded-xl border border-[#D1D1D1] bg-[#FAF9F5] px-3 py-2 text-left text-sm font-semibold outline-none focus-visible:ring-3 focus-visible:ring-ring/50"
            >
              {tr(GUIDE.subToggle, lang)}
              <span aria-hidden className={`flex h-6 w-10 shrink-0 items-center rounded-full p-0.5 transition-colors ${detail ? "bg-[#0F6E56]" : "bg-[#B8B8B8]"}`}>
                <span className={`size-5 rounded-full bg-white transition-transform ${detail ? "translate-x-4" : ""}`} />
              </span>
            </button>
            <VietnamMap lang={lang} detail={detail} />
            {detail && <p className="text-[13px] leading-snug text-[#5E5E5E]">{tr(GUIDE.subMapNote, lang)}</p>}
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

            <section className="flex flex-col gap-2.5" aria-label={tr(GUIDE.subHeading, lang)}>
              <h2 className="text-lg font-semibold md:text-xl">{tr(GUIDE.subHeading, lang)}</h2>
              <p className="text-[15px] leading-normal text-[#2C2C2C]">{tr(GUIDE.subIntro, lang)}</p>
              <div className="grid grid-cols-1 gap-2.5 lg:grid-cols-3">
                {SUB_REGIONS.map((group) => {
                  const style = REGIONS.find((region) => region.id === group.id);
                  return (
                    <div
                      key={group.id}
                      className="rounded-2xl border-2 bg-white px-3 py-2.5"
                      style={{ borderColor: style?.stroke }}
                    >
                      <h3 className="mb-1.5 flex items-center gap-2 text-sm font-semibold">
                        <span aria-hidden className="size-3.5 shrink-0 rounded" style={{ background: style?.fill, border: `1.5px solid ${style?.stroke}` }} />
                        {tr(group.name, lang)}
                      </h3>
                      <ul className="flex flex-col gap-1.5">
                        {group.parts.map((part) => (
                          <li key={part.name.en} className="text-[14px] leading-snug">
                            <span className="font-semibold">{tr(part.name, lang)}</span>
                            {part.places && <span lang="vi" className="block text-[13px] text-[#5E5E5E]">{part.places}</span>}
                          </li>
                        ))}
                      </ul>
                    </div>
                  );
                })}
              </div>
              <p className="text-[13px] leading-snug text-[#5E5E5E]">{tr(GUIDE.subNote, lang)}</p>
            </section>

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
