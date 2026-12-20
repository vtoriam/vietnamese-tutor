/** Research survey questions. Answers are saved by id, so keep ids stable once data is collected. */

export type SurveyValue = string | number | null;
export type SurveyAnswers = Record<string, SurveyValue>;

export type SurveyQuestion = {
  id: string;
  label: string;
  kind: "choice" | "scale" | "text";
  options?: { id: string; label: string }[];
  /** End labels for a 1-5 scale. */
  scaleLabels?: [string, string];
  optional?: boolean;
  /** Questions with the same group are shown under one heading. */
  group?: string;
  hint?: string;
};

const YES_NO = [
  { id: "yes", label: "Yes" },
  { id: "no", label: "No" },
];

/** Part A: once, before practice. */
export const BACKGROUND_QUESTIONS: SurveyQuestion[] = [
  {
    id: "learning_time",
    label: "How long have you been learning Vietnamese?",
    kind: "choice",
    options: [
      { id: "none", label: "Not at all" },
      { id: "under_6m", label: "Under 6 months" },
      { id: "6_12m", label: "6-12 months" },
      { id: "1_2y", label: "1-2 years" },
      { id: "over_2y", label: "More than 2 years" },
    ],
  },
  { id: "first_language", label: "What is your first language?", kind: "text" },
  {
    id: "tonal_language",
    label: "Do you speak another tonal language (e.g. Mandarin, Cantonese, Thai)?",
    kind: "choice",
    options: YES_NO,
  },
];

/** Part B: after each word or phrase, before moving on. */
export const ITEM_QUESTIONS: SurveyQuestion[] = [
  {
    id: "understood",
    label: "Did you understand what to change?",
    kind: "choice",
    options: [
      { id: "yes", label: "Yes" },
      { id: "partly", label: "Partly" },
      { id: "no", label: "No" },
    ],
  },
  {
    id: "helpful",
    label: "How helpful was this feedback?",
    kind: "scale",
    scaleLabels: ["Not helpful", "Very helpful"],
  },
  {
    id: "judged_correctly",
    label: "Do you think your tone was judged correctly?",
    kind: "choice",
    options: [...YES_NO, { id: "not_sure", label: "Not sure" }],
  },
  {
    id: "additional_info",
    label: "Additional information",
    kind: "text",
    optional: true,
    hint: "Anything else about this word: what was confusing, what helped, or what you noticed.",
  },
];

const AGREE: [string, string] = ["Strongly disagree", "Strongly agree"];

/** Part C: once, at the end of the session. */
export const FINAL_QUESTIONS: SurveyQuestion[] = [
  { id: "teacher_clear", group: "The teacher's feedback", label: "It was clear", kind: "scale", scaleLabels: AGREE, optional: true,
    hint: "Skip these three if you haven't had feedback from the teacher yet." },
  { id: "teacher_trusted", group: "The teacher's feedback", label: "I trusted it was correct", kind: "scale", scaleLabels: AGREE, optional: true },
  { id: "teacher_improved", group: "The teacher's feedback", label: "It helped me improve my tones", kind: "scale", scaleLabels: AGREE, optional: true },
  { id: "app_clear", group: "The app's feedback", label: "It was clear", kind: "scale", scaleLabels: AGREE },
  { id: "app_trusted", group: "The app's feedback", label: "I trusted it was correct", kind: "scale", scaleLabels: AGREE },
  { id: "app_improved", group: "The app's feedback", label: "It helped me improve my tones", kind: "scale", scaleLabels: AGREE },
  {
    id: "helped_more",
    group: "Overall",
    label: "Which helped you more?",
    kind: "choice",
    options: [
      { id: "no_teacher", label: "I haven't had the teacher's feedback" },
      { id: "teacher", label: "The teacher" },
      { id: "app", label: "The app" },
      { id: "same", label: "About the same" },
    ],
  },
  {
    id: "most_useful_part",
    group: "Overall",
    label: "Which part of the app was most useful?",
    kind: "choice",
    options: [
      { id: "mouth_pictures", label: "Mouth-shape pictures" },
      { id: "native_audio", label: "Native speaker audio" },
      { id: "pitch_explanation", label: "Pitch explanation" },
      { id: "written_feedback", label: "Written feedback" },
    ],
  },
  { id: "would_use", group: "Overall", label: "Would you use this app to practise on your own?", kind: "scale",
    scaleLabels: ["Definitely not", "Definitely"] },
  { id: "confusing", group: "Overall", label: "Was any of the app's feedback confusing or wrong?", kind: "text", optional: true },
  { id: "improve", group: "Overall", label: "One thing you would improve", kind: "text", optional: true },
];

/** Survey is on for participants; add ?survey=off to the address for demos and testing. */
export const SURVEY_ON = new URLSearchParams(window.location.search).get("survey") !== "off";
