import { useEffect, useState } from "react";
import { getReferenceFormOptions, registerSpeaker, type FormOptions } from "@/api/client";
import { SignaturePad } from "@/components/SignaturePad";
import { Button } from "@/components/ui/button";

type SpeakerFormProps = {
  speaker: string;
  /** Called once the signed form has been saved. */
  onDone: () => void;
};

// Every word on the form, in both languages. Vietnamese is the default: formal but plain.
const TEXT = {
  vi: {
    title: "Thông tin người đọc mẫu",
    intro: "Xin vui lòng điền đầy đủ các thông tin dưới đây và ký tên trước khi bắt đầu ghi âm.",
    name: "Họ và tên (viết bằng tiếng Việt)",
    dob: "Ngày sinh",
    gender: "Giới tính",
    country: "Quốc gia nơi bạn đang sinh sống",
    countryOther: "Tên quốc gia",
    city: "Thành phố quê quán",
    province: "Tỉnh quê quán",
    dialect: "Giọng nói của bạn",
    choose: "Chọn...",
    consent: "Đồng ý tham gia",
    agree: "Tôi đã đọc và đồng ý với nội dung trên",
    signature: "Chữ ký (dùng chuột hoặc ngón tay)",
    clear: "Xóa chữ ký",
    submit: "Ký tên và tiếp tục",
    saving: "Đang lưu...",
    missing: "Xin điền đầy đủ các mục, đồng ý với nội dung trên và ký tên để tiếp tục.",
    loading: "Đang tải biểu mẫu...",
  },
  en: {
    title: "Reference speaker details",
    intro: "Please fill in every field below and sign before the recording starts.",
    name: "Full name (written in Vietnamese)",
    dob: "Date of birth",
    gender: "Gender",
    country: "Country where you live",
    countryOther: "Country name",
    city: "Home city",
    province: "Home province",
    dialect: "Your dialect",
    choose: "Choose...",
    consent: "Consent",
    agree: "I have read and agree to the statements above",
    signature: "Signature (use your mouse or finger)",
    clear: "Clear signature",
    submit: "Sign and continue",
    saving: "Saving...",
    missing: "Please fill in every field, agree to the statements above and sign to continue.",
    loading: "Loading the form...",
  },
} as const;

/**
 * The form a native reference speaker fills in and signs before recording (developer-only page).
 * Vietnamese by default, with a toggle to English for every label and for the consent text.
 * The choices and the consent text come from the API, which also checks every answer.
 */
export function SpeakerForm({ speaker, onDone }: SpeakerFormProps) {
  const [options, setOptions] = useState<FormOptions | null>(null);
  const [lang, setLang] = useState<"vi" | "en">("vi");
  const [name, setName] = useState("");
  const [dob, setDob] = useState("");
  const [gender, setGender] = useState("");
  const [country, setCountry] = useState("");
  const [countryOther, setCountryOther] = useState("");
  const [city, setCity] = useState("");
  const [province, setProvince] = useState("");
  const [dialect, setDialect] = useState("");
  const [agreed, setAgreed] = useState(false);
  const [signature, setSignature] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    getReferenceFormOptions()
      .then(setOptions)
      .catch((exc) => setError(exc instanceof Error ? exc.message : String(exc)));
  }, []);

  const t = TEXT[lang];

  if (!options) {
    return (
      <main className="stage-one">
        <p role={error ? "alert" : undefined}>{error ?? t.loading}</p>
      </main>
    );
  }

  const today = new Date().toISOString().slice(0, 10);
  const complete =
    name.trim() && dob && gender && country && (country !== "other" || countryOther.trim()) &&
    city.trim() && province && dialect && agreed && signature;

  const submit = async () => {
    if (!complete || !signature) {
      return;
    }
    setSaving(true);
    setError(null);
    try {
      await registerSpeaker(speaker, {
        name_vi: name.trim(),
        date_of_birth: dob,
        gender,
        country,
        country_other: country === "other" ? countryOther.trim() : null,
        home_city: city.trim(),
        home_province: province,
        dialect,
        consent_version: options.consent.version,
        consent_agreed: agreed,
        signature_png: signature,
      });
      onDone();
    } catch (exc) {
      setError(exc instanceof Error ? exc.message : String(exc));
    } finally {
      setSaving(false);
    }
  };

  const choiceLabel = (choice: { vi: string; en: string }) => (lang === "vi" ? choice.vi : choice.en);

  return (
    <main className="stage-one">
      <section className="survey-card demo-notice" lang={lang} aria-labelledby="speaker-form-heading">
        <div className="demo-notice-toggle" role="group" aria-label="Ngôn ngữ / Language">
          <button type="button" aria-pressed={lang === "vi"} onClick={() => setLang("vi")}>Tiếng Việt</button>
          <button type="button" aria-pressed={lang === "en"} onClick={() => setLang("en")}>English</button>
        </div>
        <h2 id="speaker-form-heading">{t.title}</h2>
        <p className="survey-intro">{t.intro}</p>

        <label className="survey-question">
          <span className="field-label">{t.name}</span>
          <input type="text" value={name} maxLength={100} onChange={(event) => setName(event.target.value)} />
        </label>

        <label className="survey-question">
          <span className="field-label">{t.dob}</span>
          <input type="date" value={dob} max={today} onChange={(event) => setDob(event.target.value)} />
        </label>

        <label className="survey-question">
          <span className="field-label">{t.gender}</span>
          <select value={gender} onChange={(event) => setGender(event.target.value)}>
            <option value="">{t.choose}</option>
            {options.genders.map((item) => (
              <option key={item.value} value={item.value}>{choiceLabel(item)}</option>
            ))}
          </select>
        </label>

        <label className="survey-question">
          <span className="field-label">{t.country}</span>
          <select value={country} onChange={(event) => setCountry(event.target.value)}>
            <option value="">{t.choose}</option>
            {options.countries.map((item) => (
              <option key={item.value} value={item.value}>{item.label}</option>
            ))}
          </select>
        </label>
        {country === "other" ? (
          <label className="survey-question">
            <span className="field-label">{t.countryOther}</span>
            <input type="text" value={countryOther} maxLength={100} onChange={(event) => setCountryOther(event.target.value)} />
          </label>
        ) : null}

        <label className="survey-question">
          <span className="field-label">{t.city}</span>
          <input type="text" value={city} maxLength={100} onChange={(event) => setCity(event.target.value)} />
        </label>

        <label className="survey-question">
          <span className="field-label">{t.province}</span>
          <select value={province} onChange={(event) => setProvince(event.target.value)}>
            <option value="">{t.choose}</option>
            {options.provinces.map((group) => (
              <optgroup key={group.group} label={group.group}>
                {group.names.map((provinceName) => (
                  <option key={provinceName} value={provinceName}>{provinceName}</option>
                ))}
              </optgroup>
            ))}
            <option value={options.outside_vietnam}>{options.outside_vietnam}</option>
          </select>
        </label>

        <label className="survey-question">
          <span className="field-label">{t.dialect}</span>
          <select value={dialect} onChange={(event) => setDialect(event.target.value)}>
            <option value="">{t.choose}</option>
            {options.dialects.map((item) => (
              <option key={item.value} value={item.value}>{choiceLabel(item)}</option>
            ))}
          </select>
        </label>

        <h3 className="survey-group">{t.consent}</h3>
        <ul className="consent-text">
          {options.consent[lang].map((line) => (
            <li key={line}>{line}</li>
          ))}
        </ul>
        <label className="consent-agree">
          <input type="checkbox" checked={agreed} onChange={(event) => setAgreed(event.target.checked)} />
          <span>{t.agree}</span>
        </label>

        <fieldset className="survey-question">
          <legend>{t.signature}</legend>
          <SignaturePad onChange={setSignature} clearLabel={t.clear} />
        </fieldset>

        {error ? <p className="survey-error" role="alert">{error}</p> : null}
        <Button type="button" className="survey-submit" onClick={() => void submit()} disabled={!complete || saving}>
          {saving ? t.saving : t.submit}
        </Button>
        {!complete ? (
          <p className="survey-missing">{t.missing}</p>
        ) : null}
      </section>
    </main>
  );
}
