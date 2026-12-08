"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";
import { api, ApiError, errorText, type FieldErrors, messageOf } from "@/lib/api";
import type { Confirmation, FormField, PublicEvent } from "@/lib/types";

const PHONE = /^\+?[0-9][0-9\s-]{6,17}$/;
const EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const control = "w-full rounded-lg border border-current/25 bg-transparent px-3 py-2.5 aria-[invalid=true]:border-red-500";

type Answer = string | string[];

/** Mirrors the server rules for quick feedback. The server remains the authority. */
function check(field: FormField, value: Answer | undefined): string | undefined {
  const empty = !value || (Array.isArray(value) ? value.length === 0 : !value.trim());
  if (empty) return field.required ? "This field is required." : undefined;
  if (Array.isArray(value)) return undefined;
  const text = value.trim();
  const { min, max, min_length, max_length } = field.rules;
  if (field.field_type === "email" && !EMAIL.test(text)) return "Enter a valid email address.";
  if (field.field_type === "phone" && !PHONE.test(text)) return "Enter a valid phone number.";
  if (field.field_type === "number") {
    if (min !== undefined && Number(text) < min) return `Must be at least ${min}.`;
    if (max !== undefined && Number(text) > max) return `Must be at most ${max}.`;
  }
  if (min_length && text.length < min_length) return `Use at least ${min_length} characters.`;
  if (max_length && text.length > max_length) return `Use at most ${max_length} characters.`;
  return undefined;
}

function Control({ field, value, error, onChange }: {
  field: FormField;
  value: Answer | undefined;
  error?: string;
  onChange: (value: Answer) => void;
}) {
  const id = `field-${field.key}`;
  const shared = { id, "aria-invalid": Boolean(error), "aria-describedby": error ? `${id}-error` : undefined, className: control };
  const text = typeof value === "string" ? value : "";

  if (field.field_type === "radio" || field.field_type === "checkbox") {
    const selected = Array.isArray(value) ? value : [text];
    return (
      <div className="flex flex-wrap gap-x-5 gap-y-2">
        {field.options.map((option) => (
          <label key={option} className="flex items-center gap-2">
            <input
              type={field.field_type}
              name={field.key}
              checked={selected.includes(option)}
              onChange={(e) =>
                onChange(
                  field.field_type === "radio"
                    ? option
                    : e.target.checked
                      ? [...(Array.isArray(value) ? value : []), option]
                      : selected.filter((item) => item !== option),
                )
              }
              className="size-4"
              style={{ accentColor: "var(--event-primary)" }}
            />
            {option}
          </label>
        ))}
      </div>
    );
  }
  if (field.field_type === "dropdown") {
    return (
      <select {...shared} value={text} onChange={(e) => onChange(e.target.value)}>
        <option value="" className="text-black">Choose…</option>
        {field.options.map((option) => (
          <option key={option} value={option} className="text-black">{option}</option>
        ))}
      </select>
    );
  }
  if (field.field_type === "long_text") {
    return <textarea {...shared} rows={3} value={text} onChange={(e) => onChange(e.target.value)} />;
  }
  const type = { email: "email", phone: "tel", number: "number", date: "date" }[field.field_type as string] ?? "text";
  return <input {...shared} type={type} value={text} onChange={(e) => onChange(e.target.value)} />;
}

export function RegistrationForm({ event, preview }: { event: PublicEvent; preview?: boolean }) {
  const router = useRouter();
  const [ticket, setTicket] = useState<number | null>(event.tickets.find((t) => t.remaining > 0)?.id ?? null);
  const [answers, setAnswers] = useState<Record<string, Answer>>({});
  const [errors, setErrors] = useState<FieldErrors>({});
  const [failure, setFailure] = useState("");
  const [busy, setBusy] = useState(false);

  async function submit(formEvent: React.FormEvent) {
    formEvent.preventDefault();
    const found: FieldErrors = {};
    for (const field of event.fields) {
      const message = check(field, answers[field.key]);
      if (message) found[field.key] = message;
    }
    if (!ticket) found.ticket_category = "Choose a ticket category.";
    setErrors(found);
    setFailure(Object.keys(found).length ? "Please correct the errors below." : "");
    if (Object.keys(found).length) return;

    setBusy(true);
    try {
      const result = await api.post<Confirmation>(`/public/events/${event.slug}/register/`, {
        ticket_category: ticket,
        answers,
      });
      router.push(`/registration/${result.code}`);
    } catch (reason) {
      setFailure(messageOf(reason));
      if (reason instanceof ApiError) setErrors(reason.errors);
      setBusy(false);
    }
  }

  return (
    <form onSubmit={submit} noValidate className="space-y-5">
      {failure && <p role="alert" className="animate-shake rounded-lg border border-red-500 px-4 py-3">{failure}</p>}
      <fieldset>
        <legend className="mb-2 font-semibold">Ticket category</legend>
        <div className="grid gap-2 sm:grid-cols-2">
          {event.tickets.map((item) => (
            <label key={item.id} className="flex cursor-pointer items-start gap-3 rounded-xl border border-current/25 p-3 has-checked:border-(--event-primary) has-disabled:cursor-not-allowed has-disabled:opacity-50">
              <input type="radio" name="ticket" checked={ticket === item.id} disabled={item.remaining === 0} onChange={() => setTicket(item.id)} className="mt-1 size-4" style={{ accentColor: "var(--event-primary)" }} />
              <span>
                <span className="block font-semibold">{item.name}</span>
                {item.description && <span className="block text-sm opacity-80">{item.description}</span>}
                <span className="block text-sm">{item.remaining ? `${item.remaining} seats left` : "Sold out"}</span>
              </span>
            </label>
          ))}
        </div>
        {errorText(errors.ticket_category) && <p className="mt-1 text-sm text-red-500">{errorText(errors.ticket_category)}</p>}
      </fieldset>

      {event.fields.map((field) => {
        const error = errorText(errors[field.key]);
        const grouped = field.field_type === "radio" || field.field_type === "checkbox";
        const Label = grouped ? "p" : "label";
        return (
          <div key={field.key} role={grouped ? "group" : undefined} aria-label={grouped ? field.label : undefined}>
            <Label {...(grouped ? {} : { htmlFor: `field-${field.key}` })} className="mb-1.5 block font-medium">
              {field.label}
              {field.required && " *"}
            </Label>
            <Control field={field} value={answers[field.key]} error={error} onChange={(value) => setAnswers((all) => ({ ...all, [field.key]: value }))} />
            {error && <p id={`field-${field.key}-error`} className="mt-1 text-sm text-red-500">{error}</p>}
          </div>
        );
      })}

      <button
        type="submit"
        disabled={busy || preview}
        className="w-full rounded-lg px-5 py-3 font-bold transition active:scale-[0.98] disabled:opacity-60"
        style={{ background: "var(--event-primary)", color: "var(--event-on-primary)" }}
      >
        {preview ? "Registration is disabled in preview" : busy ? "Registering…" : "Register"}
      </button>
    </form>
  );
}
