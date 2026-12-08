"use client";

import { useEffect, useId, useRef } from "react";
import { buttonClass, type Variant } from "@/components/button-class";

export { buttonClass };

export function Button({
  variant,
  small,
  busy,
  className = "",
  children,
  ...props
}: React.ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: Variant;
  small?: boolean;
  busy?: boolean;
}) {
  return (
    <button
      type="button"
      {...props}
      disabled={busy || props.disabled}
      aria-busy={busy}
      className={`${buttonClass(variant, small)} ${className}`}
    >
      {busy && <Spinner />}
      {children}
    </button>
  );
}

export function Spinner() {
  return (
    <span
      aria-hidden
      className="size-4 animate-spin rounded-full border-2 border-current border-t-transparent"
    />
  );
}

export const inputClass =
  "w-full rounded-2xl border-2 border-line bg-background px-3 py-2.5 text-text placeholder:text-muted/60 aria-[invalid=true]:border-danger";

type FieldProps = { label: string; error?: string; hint?: string; required?: boolean };

function Field({
  label,
  error,
  hint,
  required,
  id,
  children,
}: FieldProps & { id: string; children: React.ReactNode }) {
  return (
    <div className="space-y-1.5">
      <label htmlFor={id} className="block text-sm font-medium">
        {label}
        {required && <span className="text-accent"> *</span>}
      </label>
      {children}
      {hint && !error && <p className="text-xs text-muted">{hint}</p>}
      {error && (
        <p id={`${id}-error`} className="animate-shake text-sm text-danger">
          {error}
        </p>
      )}
    </div>
  );
}

function aria(id: string, error?: string) {
  return { id, "aria-invalid": Boolean(error), "aria-describedby": error ? `${id}-error` : undefined };
}

export function Input({ label, error, hint, ...props }: FieldProps & React.InputHTMLAttributes<HTMLInputElement>) {
  const id = useId();
  return (
    <Field id={id} label={label} error={error} hint={hint} required={props.required}>
      <input {...props} {...aria(id, error)} className={inputClass} />
    </Field>
  );
}

export function Textarea({ label, error, hint, ...props }: FieldProps & React.TextareaHTMLAttributes<HTMLTextAreaElement>) {
  const id = useId();
  return (
    <Field id={id} label={label} error={error} hint={hint} required={props.required}>
      <textarea rows={4} {...props} {...aria(id, error)} className={inputClass} />
    </Field>
  );
}

export function Select({ label, error, hint, children, ...props }: FieldProps & React.SelectHTMLAttributes<HTMLSelectElement>) {
  const id = useId();
  return (
    <Field id={id} label={label} error={error} hint={hint} required={props.required}>
      <select {...props} {...aria(id, error)} className={inputClass}>
        {children}
      </select>
    </Field>
  );
}

export function Card({ children, className = "" }: { children: React.ReactNode; className?: string }) {
  return (
    <section className={`rounded-[28px] border-2 border-line bg-surface/70 p-5 sm:p-7 ${className}`}>
      {children}
    </section>
  );
}

export function Alert({ kind = "error", children }: { kind?: "error" | "success"; children: React.ReactNode }) {
  if (!children) return null;
  const tone = kind === "error" ? "border-danger/50 text-danger" : "border-success/50 text-success";
  return (
    <p role={kind === "error" ? "alert" : "status"} className={`animate-rise rounded-2xl border-2 px-4 py-3 text-sm font-semibold ${tone}`}>
      {children}
    </p>
  );
}

export function Badge({ children }: { children: React.ReactNode }) {
  return (
    <span className="rounded-full bg-primary px-3 py-0.5 text-xs font-extrabold whitespace-nowrap text-background">
      {children}
    </span>
  );
}

export function Loading({ label = "Loading" }: { label?: string }) {
  return (
    <div role="status" className="flex items-center justify-center gap-3 py-16 text-muted">
      <Spinner /> {label}…
    </div>
  );
}

export function EmptyState({ title, children }: { title: string; children?: React.ReactNode }) {
  return (
    <div className="rounded-[28px] border-2 border-dashed border-line px-4 py-10 text-center">
      <p className="font-semibold">{title}</p>
      {children && <div className="mt-2 text-sm text-muted">{children}</div>}
    </div>
  );
}

export function PageTitle({ title, children }: { title: string; children?: React.ReactNode }) {
  return (
    <div className="flex flex-wrap items-center justify-between gap-3">
      <h1 className="text-3xl font-extrabold uppercase sm:text-5xl">{title}</h1>
      <div className="flex flex-wrap gap-2">{children}</div>
    </div>
  );
}

/** Native dialog: keyboard focus trapping and Escape come with the browser. */
export function Dialog({
  title,
  open,
  onClose,
  children,
}: {
  title: string;
  open: boolean;
  onClose: () => void;
  children: React.ReactNode;
}) {
  const ref = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    if (open && !ref.current?.open) ref.current?.showModal();
    if (!open) ref.current?.close();
  }, [open]);
  return (
    <dialog
      ref={ref}
      onClose={onClose}
      className="m-auto w-[min(32rem,calc(100%-2rem))] animate-rise rounded-[28px] border-2 border-line bg-surface p-6 text-text backdrop:bg-black/70"
    >
      {/* Nothing is rendered while closed, so no half-filled titles sit in the page. */}
      {open && (
        <>
          <h2 className="mb-4 text-lg font-bold">{title}</h2>
          {children}
        </>
      )}
    </dialog>
  );
}

export function ConfirmDialog({
  title,
  message,
  confirmLabel,
  open,
  busy,
  onConfirm,
  onClose,
}: {
  title: string;
  message: string;
  confirmLabel: string;
  open: boolean;
  busy?: boolean;
  onConfirm: () => void;
  onClose: () => void;
}) {
  return (
    <Dialog title={title} open={open} onClose={onClose}>
      <p className="text-muted">{message}</p>
      <div className="mt-6 flex justify-end gap-2">
        <Button variant="secondary" onClick={onClose}>
          Keep it
        </Button>
        <Button variant="danger" busy={busy} onClick={onConfirm}>
          {confirmLabel}
        </Button>
      </div>
    </Dialog>
  );
}
