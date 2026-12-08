"use client";

import { useRef, useState } from "react";
import { Alert, Button, Card, Input, Select, Textarea } from "@/components/ui";
import { api, ApiError, errorText, type FieldErrors, messageOf } from "@/lib/api";
import { toLocalInput } from "@/lib/format";
import type { EventItem } from "@/lib/types";

const STEPS = ["Basics", "Date & venue", "Organizer & media"] as const;
const CATEGORIES = ["technology", "business", "education", "cultural", "sports", "other"];
const STEP_OF: Record<string, number> = {
  name: 0, description: 0, category: 0,
  date: 1, start_time: 1, end_time: 1, mode: 1, venue: 1, online_url: 1,
};

export function EventForm({ event, onSaved }: { event?: EventItem; onSaved: (saved: EventItem) => void }) {
  const form = useRef<HTMLFormElement>(null);
  const [step, setStep] = useState(0);
  const [mode, setMode] = useState(event?.mode ?? "offline");
  const [errors, setErrors] = useState<FieldErrors>({});
  const [error, setError] = useState("");
  const [saved, setSaved] = useState("");
  const [busy, setBusy] = useState(false);

  /** Browser validation for one step; shows the message on the first invalid input. */
  function stepIsValid(index: number): boolean {
    const inputs = form.current?.querySelectorAll<HTMLInputElement>(`[data-step="${index}"] :is(input,select,textarea)`);
    return [...(inputs ?? [])].every((input) => input.reportValidity());
  }

  async function submit(formEvent: React.FormEvent<HTMLFormElement>) {
    formEvent.preventDefault();
    if (step < STEPS.length - 1 && !event) {
      if (stepIsValid(step)) setStep(step + 1);
      return;
    }
    const invalid = STEPS.findIndex((_, index) => !form.current?.querySelector(`[data-step="${index}"]:not(:has(:invalid))`));
    if (invalid >= 0) {
      setStep(invalid);
      requestAnimationFrame(() => stepIsValid(invalid));
      return;
    }

    const data = new FormData(form.current!);
    for (const name of ["banner", "logo"]) {
      if (!(data.get(name) as File).size) data.delete(name);
    }
    for (const name of ["registration_start", "registration_end"]) {
      const value = data.get(name) as string;
      if (value) data.set(name, new Date(value).toISOString());
    }

    setBusy(true);
    setError("");
    setSaved("");
    setErrors({});
    try {
      const result = event
        ? await api.patch<EventItem>(`/events/${event.id}/`, data)
        : await api.post<EventItem>("/events/", data);
      setSaved("Event saved.");
      onSaved(result);
    } catch (reason) {
      setError(messageOf(reason));
      if (reason instanceof ApiError) {
        setErrors(reason.errors);
        const first = Object.keys(reason.errors)[0];
        if (first) setStep(STEP_OF[first] ?? 2);
      }
    } finally {
      setBusy(false);
    }
  }

  const field = (name: keyof EventItem) => ({
    name,
    error: errorText(errors[name]),
    defaultValue: (event?.[name] as string | number | null) ?? "",
  });
  const panel = (index: number) => ({ "data-step": index, hidden: step !== index, className: "grid gap-4 sm:grid-cols-2" });

  return (
    <Card>
      <ol className="mb-6 flex flex-wrap gap-2">
        {STEPS.map((label, index) => (
          <li key={label}>
            <Button
              small
              variant={step === index ? "primary" : "secondary"}
              aria-current={step === index ? "step" : undefined}
              disabled={!event && index > step}
              onClick={() => setStep(index)}
            >
              {index + 1}. {label}
            </Button>
          </li>
        ))}
      </ol>
      <form ref={form} onSubmit={submit} noValidate className="space-y-4">
        <Alert>{error}</Alert>
        <Alert kind="success">{saved}</Alert>

        <div {...panel(0)}>
          <Input label="Event name" {...field("name")} maxLength={150} required />
          <Select label="Category" {...field("category")} defaultValue={event?.category ?? "technology"} required>
            {CATEGORIES.map((value) => (
              <option key={value} value={value}>{value[0].toUpperCase() + value.slice(1)}</option>
            ))}
          </Select>
          <div className="sm:col-span-2">
            <Textarea label="Description" {...field("description")} maxLength={5000} required />
          </div>
        </div>

        <div {...panel(1)}>
          <Input label="Date" {...field("date")} type="date" required />
          <Select label="Mode" name="mode" value={mode} onChange={(e) => setMode(e.target.value as EventItem["mode"])}>
            <option value="offline">Offline</option>
            <option value="online">Online</option>
          </Select>
          <Input label="Start time" {...field("start_time")} type="time" required />
          <Input label="End time" {...field("end_time")} type="time" required />
          <Input label="Venue / location" {...field("venue")} maxLength={300} required={mode === "offline"} />
          <Input label="Online meeting link" {...field("online_url")} type="url" hint="Sent only in the confirmation email." />
        </div>

        <div {...panel(2)}>
          <Input label="Organizer name" {...field("organizer_name")} required />
          <Input label="Contact email" {...field("contact_email")} type="email" required />
          <Input label="Contact phone" {...field("contact_phone")} type="tel" pattern="\+?[0-9][0-9 \-]{6,17}" required />
          <Input label="Maximum registrations" {...field("capacity")} type="number" min={1} hint="Leave empty to limit only by ticket quantities." />
          <Input label="Registration opens" name="registration_start" type="datetime-local" error={errorText(errors.registration_start)} defaultValue={toLocalInput(event?.registration_start ?? null)} />
          <Input label="Registration closes" name="registration_end" type="datetime-local" error={errorText(errors.registration_end)} defaultValue={toLocalInput(event?.registration_end ?? null)} />
          <Input label="Banner image" name="banner" type="file" accept="image/png,image/jpeg,image/webp" error={errorText(errors.banner)} hint={event?.banner ? "Choose a file to replace the current banner." : "Up to 5 MB."} />
          <Input label="Event logo" name="logo" type="file" accept="image/png,image/jpeg,image/webp" error={errorText(errors.logo)} hint={event?.logo ? "Choose a file to replace the current logo." : "Up to 5 MB."} />
        </div>

        <div className="flex justify-between gap-2">
          <Button variant="secondary" disabled={step === 0} onClick={() => setStep(step - 1)}>Back</Button>
          <Button type="submit" busy={busy}>
            {event ? "Save changes" : step < STEPS.length - 1 ? "Next" : "Create event"}
          </Button>
        </div>
      </form>
    </Card>
  );
}
