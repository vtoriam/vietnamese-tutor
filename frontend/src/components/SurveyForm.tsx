import { useState } from "react";
import { Button } from "@/components/ui/button";
import type { SurveyAnswers, SurveyQuestion, SurveyValue } from "@/data/survey";

type SurveyFormProps = {
  eyebrow: string;
  title: string;
  intro?: string;
  questions: SurveyQuestion[];
  submitLabel: string;
  /** Saves the answers; a rejection shows an error with Try again / Continue without saving. */
  onSubmit: (answers: SurveyAnswers) => Promise<void>;
  /** Called after a save, or when the learner continues without saving. */
  onDone: () => void;
};

export function SurveyForm({ eyebrow, title, intro, questions, submitLabel, onSubmit, onDone }: SurveyFormProps) {
  const [answers, setAnswers] = useState<SurveyAnswers>({});
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const set = (id: string, value: SurveyValue) => setAnswers((current) => ({ ...current, [id]: value }));
  const isAnswered = (question: SurveyQuestion) => {
    const value = answers[question.id];
    return value !== undefined && value !== null && String(value).trim() !== "";
  };
  const missing = questions.filter((question) => !question.optional && !isAnswered(question));

  const submit = async () => {
    setSaving(true);
    setError(null);
    const complete: SurveyAnswers = {};
    for (const question of questions) {
      const value = answers[question.id];
      complete[question.id] = typeof value === "string" ? value.trim() || null : value ?? null;
    }
    try {
      await onSubmit(complete);
      onDone();
    } catch (exc) {
      setError(exc instanceof Error ? exc.message : String(exc));
    } finally {
      setSaving(false);
    }
  };

  return (
    <section className="survey-card" aria-labelledby="survey-heading">
      <p className="eyebrow">{eyebrow}</p>
      <h2 id="survey-heading">{title}</h2>
      {intro ? <p className="survey-intro">{intro}</p> : null}
      {questions.map((question, index) => {
        const heading = question.group && question.group !== questions[index - 1]?.group ? question.group : null;
        return (
          <div key={question.id}>
            {heading ? <h3 className="survey-group">{heading}</h3> : null}
            <SurveyField question={question} value={answers[question.id]} onChange={(value) => set(question.id, value)} />
          </div>
        );
      })}
      {error ? (
        <div className="survey-error" role="alert">
          <p>Your answers could not be saved. ({error})</p>
          <Button type="button" variant="outline" onClick={onDone}>Continue without saving</Button>
        </div>
      ) : null}
      <Button type="button" className="survey-submit" onClick={() => void submit()} disabled={saving || missing.length > 0}>
        {saving ? "Saving..." : error ? "Try again" : submitLabel}
      </Button>
      {missing.length > 0 ? <p className="survey-missing">Answer the questions above to continue.</p> : null}
    </section>
  );
}

function SurveyField({ question, value, onChange }: {
  question: SurveyQuestion;
  value: SurveyValue | undefined;
  onChange: (value: SurveyValue) => void;
}) {
  const label = (
    <legend>
      {question.label}
      {question.optional ? <span className="survey-optional"> (optional)</span> : null}
    </legend>
  );
  const hint = question.hint ? <p className="survey-hint">{question.hint}</p> : null;

  if (question.kind === "text") {
    return (
      <fieldset className="survey-question">
        {label}
        {hint}
        <textarea
          rows={question.optional ? 3 : 1}
          value={typeof value === "string" ? value : ""}
          onChange={(event) => onChange(event.target.value)}
        />
      </fieldset>
    );
  }

  const options = question.kind === "scale"
    ? [1, 2, 3, 4, 5].map((n) => ({ id: n, label: String(n) }))
    : (question.options ?? []);
  return (
    <fieldset className="survey-question">
      {label}
      {hint}
      <div className={question.kind === "scale" ? "survey-scale" : "survey-choices"} role="radiogroup">
        {options.map((option) => (
          <button
            type="button"
            key={option.id}
            role="radio"
            aria-checked={value === option.id}
            className={`survey-option${value === option.id ? " survey-option-selected" : ""}`}
            onClick={() => onChange(value === option.id && question.optional ? null : option.id)}
          >
            {option.label}
          </button>
        ))}
      </div>
      {question.kind === "scale" && question.scaleLabels ? (
        <div className="survey-scale-labels"><span>1 = {question.scaleLabels[0]}</span><span>5 = {question.scaleLabels[1]}</span></div>
      ) : null}
    </fieldset>
  );
}
