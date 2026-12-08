"use client";

import { useParams } from "next/navigation";
import { useState } from "react";
import { Alert, Badge, Button, Card, ConfirmDialog, Dialog, Input, Loading, PageTitle, Select, Textarea } from "@/components/ui";
import { api, messageOf } from "@/lib/api";
import type { FieldType, FormField } from "@/lib/types";
import { useApi } from "@/lib/use-api";

const TYPES: [FieldType, string][] = [
  ["short_text", "Short text"],
  ["long_text", "Long text"],
  ["email", "Email"],
  ["phone", "Phone"],
  ["number", "Number"],
  ["dropdown", "Dropdown"],
  ["radio", "Radio"],
  ["checkbox", "Checkbox"],
  ["date", "Date"],
];
const SUGGESTIONS: { label: string; field_type: FieldType; options?: string[] }[] = [
  { label: "College / University", field_type: "short_text" },
  { label: "Course / Branch", field_type: "short_text" },
  { label: "Year of study", field_type: "dropdown", options: ["1st", "2nd", "3rd", "4th"] },
  { label: "Company", field_type: "short_text" },
  { label: "Designation", field_type: "short_text" },
  { label: "Age", field_type: "number" },
  { label: "Gender", field_type: "radio", options: ["Female", "Male", "Other", "Prefer not to say"] },
  { label: "Address", field_type: "long_text" },
];
const CHOICE = ["dropdown", "radio", "checkbox"];

export default function FormBuilderPage() {
  const { id } = useParams<{ id: string }>();
  const base = `/events/${id}/fields/`;
  const { data, error, loading, reload } = useApi<FormField[]>(base);
  const [editing, setEditing] = useState<FormField | "new" | null>(null);
  const [removing, setRemoving] = useState<FormField | null>(null);
  const [failure, setFailure] = useState("");
  const [busy, setBusy] = useState(false);

  function close() {
    setEditing(null);
    setRemoving(null);
    setFailure("");
  }

  async function run(work: () => Promise<unknown>) {
    setBusy(true);
    setFailure("");
    try {
      await work();
      close();
      reload();
    } catch (reason) {
      setFailure(messageOf(reason));
      setRemoving(null);
    } finally {
      setBusy(false);
    }
  }

  if (loading) return <Loading />;
  if (!data) return <Alert>{error}</Alert>;

  function move(index: number, step: -1 | 1) {
    const ids = data!.map((field) => field.id);
    [ids[index], ids[index + step]] = [ids[index + step], ids[index]];
    run(() => api.post(`${base}reorder/`, { ids }));
  }

  const used = new Set(data.map((field) => field.label));

  return (
    <>
      <PageTitle title="Registration form">
        <Button onClick={() => setEditing("new")}>Add field</Button>
      </PageTitle>
      {!editing && <Alert>{failure}</Alert>}
      <Card>
        <p className="mb-2 text-sm text-muted">Quick add</p>
        <div className="flex flex-wrap gap-2">
          {SUGGESTIONS.filter((item) => !used.has(item.label)).map((item) => (
            <Button key={item.label} small variant="secondary" disabled={busy} onClick={() => run(() => api.post(base, item))}>
              + {item.label}
            </Button>
          ))}
        </div>
      </Card>
      <ol className="space-y-2">
        {data.map((field, index) => (
          <li key={field.id} className="flex animate-rise flex-wrap items-center justify-between gap-2 rounded-xl border border-line px-4 py-3">
            <div>
              <p className="font-semibold">
                {field.label} {field.required && <Badge>Required</Badge>}
              </p>
              <p className="text-sm text-muted">
                {TYPES.find(([value]) => value === field.field_type)?.[1]}
                {field.options.length > 0 && `: ${field.options.join(", ")}`}
              </p>
            </div>
            <div className="flex gap-1">
              <Button small variant="ghost" aria-label={`Move ${field.label} up`} disabled={busy || index === 0} onClick={() => move(index, -1)}>↑</Button>
              <Button small variant="ghost" aria-label={`Move ${field.label} down`} disabled={busy || index === data.length - 1} onClick={() => move(index, 1)}>↓</Button>
              <Button small variant="secondary" onClick={() => setEditing(field)}>Edit</Button>
              <Button small variant="danger" disabled={field.is_locked} title={field.is_locked ? "Always collected" : undefined} onClick={() => setRemoving(field)}>Remove</Button>
            </div>
          </li>
        ))}
      </ol>

      <Dialog title={editing === "new" ? "New field" : "Edit field"} open={editing !== null} onClose={close}>
        {editing !== null && (
          <FieldEditor
            field={editing === "new" ? null : editing}
            busy={busy}
            failure={failure}
            onCancel={close}
            onEdit={() => setFailure("")}
            onSave={(body) => run(() => (editing === "new" ? api.post(base, body) : api.patch(`${base}${editing.id}/`, body)))}
          />
        )}
      </Dialog>
      <ConfirmDialog
        open={removing !== null}
        title={`Remove "${removing?.label}"?`}
        message="Visitors will no longer see it. Answers already collected are kept."
        confirmLabel="Remove"
        busy={busy}
        onClose={close}
        onConfirm={() => run(() => api.delete(`${base}${removing!.id}/`))}
      />
    </>
  );
}

function FieldEditor({
  field,
  busy,
  failure,
  onSave,
  onCancel,
  onEdit,
}: {
  field: FormField | null;
  busy: boolean;
  failure: string;
  onSave: (body: Record<string, unknown>) => void;
  onCancel: () => void;
  onEdit: () => void;
}) {
  const [type, setType] = useState<FieldType>(field?.field_type ?? "short_text");
  const isText = type === "short_text" || type === "long_text";

  function submit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    const rules: Record<string, number> = {};
    for (const name of ["min_length", "max_length", "min", "max"]) {
      const value = form.get(name);
      if (value) rules[name] = Number(value);
    }
    onSave({
      label: form.get("label"),
      field_type: type,
      required: field?.is_locked ? true : form.get("required") === "on",
      options: String(form.get("options") ?? "").split("\n").map((line) => line.trim()).filter(Boolean),
      rules,
    });
  }

  const rule = (name: keyof FormField["rules"], label: string) => (
    <Input label={label} name={name} type="number" step="any" defaultValue={field?.rules[name]} />
  );

  return (
    <form onSubmit={submit} onChange={onEdit} className="space-y-4">
      <Alert>{failure}</Alert>
      <Input label="Label" name="label" defaultValue={field?.label} maxLength={120} required />
      <Select label="Type" value={type} disabled={Boolean(field?.role)} onChange={(e) => setType(e.target.value as FieldType)}>
        {TYPES.map(([value, label]) => (
          <option key={value} value={value}>{label}</option>
        ))}
      </Select>
      {CHOICE.includes(type) && (
        <Textarea label="Options (one per line)" name="options" defaultValue={field?.options.join("\n")} required />
      )}
      {isText && (
        <div className="grid grid-cols-2 gap-3">{rule("min_length", "Min length")}{rule("max_length", "Max length")}</div>
      )}
      {type === "number" && <div className="grid grid-cols-2 gap-3">{rule("min", "Minimum")}{rule("max", "Maximum")}</div>}
      <label className="flex items-center gap-2 text-sm">
        <input type="checkbox" name="required" defaultChecked={field?.required} disabled={field?.is_locked} className="size-4 accent-primary" />
        Mandatory
      </label>
      <div className="flex justify-end gap-2">
        <Button variant="secondary" onClick={onCancel}>Close</Button>
        <Button type="submit" busy={busy}>Save field</Button>
      </div>
    </form>
  );
}
