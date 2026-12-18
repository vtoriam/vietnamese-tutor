import { useEffect, useState } from "react";
import { getReferenceFormOptions, registerSpeaker, type FormOptions } from "@/api/client";
import { SignaturePad } from "@/components/SignaturePad";
import { Button } from "@/components/ui/button";

type SpeakerFormProps = {
  speaker: string;
  /** Called once the signed form has been saved. */
  onDone: () => void;
};

/**
 * The form a native reference speaker fills in and signs before recording (developer-only page).
 * Labels are Vietnamese first with English beside them; the consent text has a language toggle.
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

  if (!options) {
    return (
      <main className="stage-one">
        <p role={error ? "alert" : undefined}>{error ?? "Loading the form..."}</p>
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
        <h2 id="speaker-form-heading">{lang === "vi" ? "Thông tin người đọc mẫu" : "Reference speaker details"}</h2>

        <label className="survey-question">
          <span className="field-label">Họ và tên (tiếng Việt) / Full name in Vietnamese</span>
          <input type="text" value={name} maxLength={100} onChange={(event) => setName(event.target.value)} />
        </label>

        <label className="survey-question">
          <span className="field-label">Ngày sinh / Date of birth</span>
          <input type="date" value={dob} max={today} onChange={(event) => setDob(event.target.value)} />
        </label>

        <label className="survey-question">
          <span className="field-label">Giới tính / Gender</span>
          <select value={gender} onChange={(event) => setGender(event.target.value)}>
            <option value="">—</option>
            {options.genders.map((item) => (
              <option key={item.value} value={item.value}>{choiceLabel(item)}</option>
            ))}
          </select>
        </label>

        <label className="survey-question">
          <span className="field-label">Quốc gia đang sống / Country of residence</span>
          <select value={country} onChange={(event) => setCountry(event.target.value)}>
            <option value="">—</option>
            {options.countries.map((item) => (
              <option key={item.value} value={item.value}>{item.label}</option>
            ))}
          </select>
        </label>
        {country === "other" ? (
          <label className="survey-question">
            <span className="field-label">Tên quốc gia / Country name</span>
            <input type="text" value={countryOther} maxLength={100} onChange={(event) => setCountryOther(event.target.value)} />
          </label>
        ) : null}

        <label className="survey-question">
          <span className="field-label">Thành phố quê quán / Home city</span>
          <input type="text" value={city} maxLength={100} onChange={(event) => setCity(event.target.value)} />
        </label>

        <label className="survey-question">
          <span className="field-label">Tỉnh quê quán / Home province</span>
          <select value={province} onChange={(event) => setProvince(event.target.value)}>
            <option value="">—</option>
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
          <span className="field-label">Giọng đang nói / Dialect spoken</span>
          <select value={dialect} onChange={(event) => setDialect(event.target.value)}>
            <option value="">—</option>
            {options.dialects.map((item) => (
              <option key={item.value} value={item.value}>{choiceLabel(item)}</option>
            ))}
          </select>
        </label>

        <h3 className="survey-group">{lang === "vi" ? "Đồng ý tham gia" : "Consent"}</h3>
        <ul className="consent-text">
          {options.consent[lang].map((line) => (
            <li key={line}>{line}</li>
          ))}
        </ul>
        <label className="consent-agree">
          <input type="checkbox" checked={agreed} onChange={(event) => setAgreed(event.target.checked)} />
          <span>Tôi đã đọc và đồng ý / I have read and agree</span>
        </label>

        <fieldset className="survey-question">
          <legend>Chữ ký / Signature</legend>
          <SignaturePad onChange={setSignature} clearLabel="Xóa / Clear" />
        </fieldset>

        {error ? <p className="survey-error" role="alert">{error}</p> : null}
        <Button type="button" className="survey-submit" onClick={() => void submit()} disabled={!complete || saving}>
          {saving ? "Saving..." : lang === "vi" ? "Ký và tiếp tục" : "Sign and continue"}
        </Button>
        {!complete ? (
          <p className="survey-missing">Điền đủ các mục, đồng ý và ký tên / Fill in every field, agree and sign.</p>
        ) : null}
      </section>
    </main>
  );
}
