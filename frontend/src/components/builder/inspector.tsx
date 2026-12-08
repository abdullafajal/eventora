"use client";

/* eslint-disable @next/next/no-img-element -- uploads are served by the API, any size. */
import { useState } from "react";
import { Alert, Button, Input, Select, Textarea, inputClass } from "@/components/ui";
import { api, messageOf } from "@/lib/api";
import { BLOCKS, type InputSpec } from "@/lib/blocks";
import type { BlockStyle, Section, SectionItem } from "@/lib/types";

function ImageInput({ uploadPath, label, value, onChange }: { uploadPath: string; label: string; value: string; onChange: (url: string) => void }) {
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function upload(file: File | undefined) {
    if (!file) return;
    const body = new FormData();
    body.set("image", file);
    setBusy(true);
    setError("");
    try {
      onChange((await api.post<{ url: string }>(uploadPath, body)).url);
    } catch (reason) {
      setError(messageOf(reason));
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="space-y-2">
      <label className="block text-sm font-medium">
        {label}
        <input type="file" accept="image/png,image/jpeg,image/webp" disabled={busy} onChange={(e) => upload(e.target.files?.[0])} className={`${inputClass} mt-1.5 text-xs`} />
      </label>
      {busy && <p role="status" className="text-sm text-muted">Uploading…</p>}
      <Alert>{error}</Alert>
      {value && (
        <div className="flex items-center gap-3">
          <img src={value} alt="" className="size-14 rounded-lg object-cover" />
          <Button small variant="ghost" onClick={() => onChange("")}>Remove image</Button>
        </div>
      )}
    </div>
  );
}

function Inputs({ uploadPath, specs, values, onChange }: { uploadPath: string; specs: InputSpec[]; values: SectionItem; onChange: (key: string, value: string) => void }) {
  return (
    <div className="space-y-3">
      {specs.map((spec) => {
        const props = { label: spec.label, value: values[spec.key] ?? "" };
        if (spec.kind === "image") return <ImageInput key={spec.key} uploadPath={uploadPath} {...props} onChange={(url) => onChange(spec.key, url)} />;
        const Control = spec.kind === "long" ? Textarea : Input;
        return <Control key={spec.key} {...props} onChange={(e) => onChange(spec.key, e.target.value)} />;
      })}
    </div>
  );
}

/** Settings of the selected block. */
export function Inspector({ uploadPath, section, onChange }: { uploadPath: string; section: Section; onChange: (changes: Partial<Section>) => void }) {
  const spec = BLOCKS[section.section_type];
  const items: SectionItem[] = section.content.items ?? [];
  const setContent = (changes: Section["content"]) => onChange({ content: { ...section.content, ...changes } as Section["content"] });
  const setItems = (next: SectionItem[]) => setContent({ items: next } as Section["content"]);
  const style = (key: keyof BlockStyle, label: string, options: [string, string][], fallback: string) => (
    <Select label={label} value={section.style?.[key] ?? fallback} onChange={(e) => onChange({ style: { ...section.style, [key]: e.target.value } })}>
      {options.map(([value, text]) => <option key={value} value={value}>{text}</option>)}
    </Select>
  );

  return (
    <div className="space-y-4">
      <h2 className="font-bold">{spec.label}</h2>
      {section.section_type !== "hero" && section.section_type !== "band" && (
        <Input label="Heading" value={section.title} maxLength={100} onChange={(e) => onChange({ title: e.target.value })} />
      )}
      <Inputs uploadPath={uploadPath} specs={spec.fields} values={section.content as SectionItem} onChange={(key, value) => setContent({ [key]: value })} />
      {spec.item && (
        <>
          {items.map((item, index) => (
            <fieldset key={index} className="space-y-3 rounded-xl border border-line p-3">
              <legend className="px-1 text-sm text-muted">Item {index + 1}</legend>
              <Inputs uploadPath={uploadPath} specs={spec.item!} values={item} onChange={(key, value) => setItems(items.map((old, i) => (i === index ? { ...old, [key]: value } : old)))} />
              <Button small variant="danger" onClick={() => setItems(items.filter((_, i) => i !== index))}>Remove item</Button>
            </fieldset>
          ))}
          <Button small variant="secondary" onClick={() => setItems([...items, {}])}>+ Add item</Button>
        </>
      )}
      <div className="space-y-3 border-t border-line pt-4">
        {style("tone", "Background", [["plain", "Page background"], ["primary", "Accent colour"], ["secondary", "Second colour"], ["tertiary", "Third colour"]], "plain")}
        {style("align", "Alignment", [["left", "Left"], ["center", "Center"]], "left")}
        {style("width", "Width", [["narrow", "Narrow"], ["normal", "Normal"], ["wide", "Wide"]], "normal")}
      </div>
    </div>
  );
}
