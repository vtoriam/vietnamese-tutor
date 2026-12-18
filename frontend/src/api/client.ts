import type { components } from "./types";
import { convertBlobToWav } from "@/lib/recording";

const apiBaseUrl = (import.meta.env.VITE_API_BASE_URL as string | undefined) ?? "http://localhost:8000";

type Session = components["schemas"]["Session"];
export type LlmModel = components["schemas"]["LlmModel"];
type Attempt = components["schemas"]["Attempt"];
type AttemptCreated = components["schemas"]["AttemptCreated"];
type Calibration = components["schemas"]["Calibration"];
type AttemptRequest = Omit<components["schemas"]["AttemptRequest"], "audio"> & {
  audio: Blob;
};

export class ApiError extends Error {
  readonly code: string;
  readonly status: number;

  constructor(
    message: string,
    code: string,
    status: number,
  ) {
    super(message);
    this.name = "ApiError";
    this.code = code;
    this.status = status;
  }
}

async function parseResponse<T>(response: Response): Promise<T> {
  if (!response.ok) {
    const body = (await response.json().catch(() => null)) as components["schemas"]["Error"] | null;
    const detail = body as (components["schemas"]["Error"] & { detail?: components["schemas"]["Error"] }) | null;
    throw new ApiError(
      detail?.detail?.message ?? detail?.message ?? `Request failed with status ${response.status}`,
      detail?.detail?.code ?? detail?.code ?? "NETWORK_ERROR",
      response.status,
    );
  }

  return (await response.json()) as T;
}

/** Starts a session. llmModel is for developer/demo use only; participants send nothing. */
export async function createSession(llmModel?: LlmModel): Promise<Session> {
  const response = await fetch(`${apiBaseUrl}/sessions`, llmModel
    ? { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ llm_model: llmModel }) }
    : { method: "POST" });
  return parseResponse<Session>(response);
}

export function getPromptAudioUrl(promptId: string): string {
  return `${apiBaseUrl}/audio/${encodeURIComponent(promptId)}`;
}

export async function createAttempt(request: AttemptRequest): Promise<AttemptCreated> {
  const wavAudio = await convertBlobToWav(request.audio).catch(() => request.audio);
  const formData = new FormData();
  formData.append("session_id", request.session_id);
  formData.append("prompt_id", request.prompt_id);
  formData.append("target_text", request.target_text);
  formData.append("unit", request.unit);
  formData.append("dialect", request.dialect);
  formData.append("feedback_language", request.feedback_language);
  formData.append("audio", wavAudio, "recording.wav");

  const response = await fetch(`${apiBaseUrl}/attempts`, {
    method: "POST",
    body: formData,
  });
  return parseResponse<AttemptCreated>(response);
}

export async function calibrateSession(sessionId: string, recordings: Blob[]): Promise<Calibration> {
  const formData = new FormData();
  for (const [index, recording] of recordings.entries()) {
    const wavAudio = await convertBlobToWav(recording).catch(() => recording);
    const extension = wavAudio.type.includes("wav") ? "wav" : "webm";
    formData.append("audio", wavAudio, `calibration-${index + 1}.${extension}`);
  }

  const response = await fetch(`${apiBaseUrl}/sessions/${encodeURIComponent(sessionId)}/calibration`, {
    method: "POST",
    body: formData,
  });
  return parseResponse<Calibration>(response);
}

export async function getAttempt(attemptId: string): Promise<Attempt> {
  const response = await fetch(`${apiBaseUrl}/attempts/${encodeURIComponent(attemptId)}`);
  return parseResponse<Attempt>(response);
}

export type SurveyAnswer = components["schemas"]["SurveyAnswer"];

/** Saves one survey answer (background, after a word, or end of session). */
export async function saveSurvey(answer: SurveyAnswer): Promise<void> {
  const response = await fetch(`${apiBaseUrl}/survey`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(answer),
  });
  await parseResponse<{ saved: boolean }>(response);
}

export type { Attempt, AttemptRequest, Calibration, Session };

// ---- Developer-only: record native reference speakers (needs ENABLE_REFERENCE_RECORDING=1 on the API) ----

export type ReferencePhrase = { num: number; text: string; syllables: number; recorded: boolean };

export async function listReferencePhrases(speaker: string, round: string): Promise<ReferencePhrase[]> {
  const response = await fetch(`${apiBaseUrl}/reference-recording/${encodeURIComponent(speaker)}/${round}`);
  return (await parseResponse<{ phrases: ReferencePhrase[] }>(response)).phrases;
}

export async function saveReferenceClip(
  speaker: string, round: string, num: number, audio: Blob,
): Promise<void> {
  const formData = new FormData();
  formData.append("consent_confirmed", "true");
  formData.append("audio", audio, "clip.webm");
  const response = await fetch(`${apiBaseUrl}/reference-recording/${encodeURIComponent(speaker)}/${round}/${num}`, {
    method: "POST",
    body: formData,
  });
  await parseResponse<unknown>(response);
}

export type Choice = { value: string; vi: string; en: string };
export type FormOptions = {
  genders: Choice[];
  dialects: Choice[];
  countries: { value: string; label: string }[];
  provinces: { group: string; names: string[] }[];
  outside_vietnam: string;
  consent: { version: string; vi: string[]; en: string[] };
};

export type SpeakerRegistration = {
  name_vi: string;
  date_of_birth: string; // YYYY-MM-DD
  gender: string;
  country: string;
  country_other: string | null;
  home_city: string;
  home_province: string;
  dialect: string;
  consent_version: string;
  consent_agreed: boolean;
  signature_png: string; // data URL of the drawn signature
};

export async function getReferenceFormOptions(): Promise<FormOptions> {
  return parseResponse<FormOptions>(await fetch(`${apiBaseUrl}/reference-recording/options`));
}

export async function isSpeakerRegistered(speaker: string): Promise<boolean> {
  const response = await fetch(`${apiBaseUrl}/reference-recording/${encodeURIComponent(speaker)}`);
  return (await parseResponse<{ registered: boolean }>(response)).registered;
}

export async function registerSpeaker(speaker: string, registration: SpeakerRegistration): Promise<void> {
  const response = await fetch(`${apiBaseUrl}/reference-recording/${encodeURIComponent(speaker)}/registration`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(registration),
  });
  await parseResponse<unknown>(response);
}
