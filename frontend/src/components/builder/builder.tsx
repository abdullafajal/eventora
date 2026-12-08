"use client";

/**
 * Drag-and-drop page builder, used for event pages and organization sites.
 * Native HTML drag and drop with a mouse; the arrow and add buttons cover touch and keyboard.
 */
import { useEffect, useState } from "react";
import { BlockView } from "@/components/blocks/block-view";
import { Inspector } from "@/components/builder/inspector";
import { Alert, Button, Select } from "@/components/ui";
import { messageOf } from "@/lib/api";
import { BLOCKS } from "@/lib/blocks";
import { FONTS, PRESETS, themeStyle } from "@/lib/theme";
import type { EventCard, Section, SectionType, Theme } from "@/lib/types";

type Block = Section & { key: string };
type Doc<Meta> = { theme: Theme; sections: Block[]; meta: Meta };
export type BuilderDocument<Meta> = { theme: Theme; sections: Section[]; meta: Meta };

let counter = 0;
const newKey = () => `block-${++counter}`;
/** The key only exists in the editor. */
const strip = (block: Block): Section => {
  const section: Section & { key?: string } = { ...block };
  delete section.key;
  return section;
};
const withKeys = <Meta,>(doc: BuilderDocument<Meta>): Doc<Meta> => ({ ...doc, sections: doc.sections.map((s) => ({ ...s, key: newKey() })) });

const COLOURS: [keyof Theme, string][] = [
  ["primary_color", "Accent"],
  ["secondary_color", "Second"],
  ["tertiary_color", "Third"],
  ["background_color", "Page"],
  ["text_color", "Text"],
];

export function Builder<Meta>({
  initial,
  palette,
  uploadPath,
  events,
  onSave,
  settings,
  header,
}: {
  initial: BuilderDocument<Meta>;
  palette: SectionType[];
  uploadPath: string;
  events?: { upcoming: EventCard[]; past: EventCard[] };
  onSave: (doc: BuilderDocument<Meta>) => Promise<BuilderDocument<Meta>>;
  /** Extra page settings, such as an event's headline. */
  settings?: (meta: Meta, change: (meta: Meta) => void) => React.ReactNode;
  header?: (meta: Meta) => React.ReactNode;
}) {
  const [doc, setDoc] = useState(() => withKeys(initial));
  const [history, setHistory] = useState<Doc<Meta>[]>([]);
  const [selected, setSelected] = useState<string | null>(null);
  const [dropAt, setDropAt] = useState<number | null>(null);
  const [dirty, setDirty] = useState(false);
  const [busy, setBusy] = useState(false);
  const [status, setStatus] = useState<{ kind: "error" | "success"; text: string } | null>(null);
  // Consecutive edits of the same block share one undo step.
  const [lastGroup, setLastGroup] = useState("");

  useEffect(() => {
    if (!dirty) return;
    const warn = (event: BeforeUnloadEvent) => event.preventDefault();
    window.addEventListener("beforeunload", warn);
    return () => window.removeEventListener("beforeunload", warn);
  }, [dirty]);

  function change(next: Doc<Meta>, group = "") {
    if (!group || group !== lastGroup) setHistory((past) => [...past.slice(-29), doc]);
    setLastGroup(group);
    setDoc(next);
    setDirty(true);
    setStatus(null);
  }

  function undo() {
    setDoc(history[history.length - 1]);
    setHistory(history.slice(0, -1));
    setDirty(true);
    setLastGroup("");
  }

  const setSections = (sections: Block[], group = "") => change({ ...doc, sections }, group);

  function create(type: SectionType, index: number) {
    const spec = BLOCKS[type];
    const block: Block = {
      key: newKey(),
      id: null as unknown as number, // The server assigns ids on save.
      section_type: type,
      title: type === "hero" || type === "band" ? "" : spec.label,
      content: spec.starter(),
      style: type === "band" ? { tone: "primary" } : {},
    };
    setSections([...doc.sections.slice(0, index), block, ...doc.sections.slice(index)]);
    setSelected(block.key);
  }

  function move(from: number, to: number) {
    if (to < 0 || to > doc.sections.length) return;
    const next = [...doc.sections];
    const [block] = next.splice(from, 1);
    next.splice(from < to ? to - 1 : to, 0, block);
    setSections(next);
  }

  function drop(event: React.DragEvent, index: number) {
    event.preventDefault();
    setDropAt(null);
    const [action, value] = event.dataTransfer.getData("text/plain").split(":");
    if (action === "new" && value in BLOCKS) create(value as SectionType, index);
    if (action === "move") {
      const from = doc.sections.findIndex((block) => block.key === value);
      if (from >= 0) move(from, index);
    }
  }

  /** Above the middle of a block means "before it", below means "after it". */
  function hover(event: React.DragEvent, index: number) {
    event.preventDefault();
    event.stopPropagation();
    const box = event.currentTarget.getBoundingClientRect();
    setDropAt(event.clientY < box.top + box.height / 2 ? index : index + 1);
  }

  async function save() {
    setBusy(true);
    setStatus(null);
    try {
      const saved = await onSave({ ...doc, sections: doc.sections.map(strip) });
      setDoc(withKeys(saved));
      setHistory([]);
      setSelected(null);
      setDirty(false);
      setStatus({ kind: "success", text: "Saved. Your page is up to date." });
    } catch (reason) {
      setStatus({ kind: "error", text: messageOf(reason) });
    } finally {
      setBusy(false);
    }
  }

  const current = doc.sections.find((block) => block.key === selected);
  const dropLine = <div aria-hidden className="h-1.5 rounded-full bg-accent" />;
  const panel = "rounded-2xl border border-line bg-surface/60 p-4 xl:sticky xl:top-4 xl:max-h-[calc(100vh-2rem)] xl:overflow-y-auto";

  return (
    <div className="space-y-3">
      <div className="flex flex-wrap items-center justify-end gap-2">
        <span role="status" className="mr-auto text-sm text-muted">{dirty ? "Unsaved changes" : "All changes saved"}</span>
        <Button small variant="secondary" disabled={!history.length} onClick={undo}>Undo</Button>
        <Button small busy={busy} disabled={!dirty} onClick={save}>Save</Button>
      </div>
      {status && <Alert kind={status.kind}>{status.text}</Alert>}

      <div className="grid items-start gap-3 xl:grid-cols-[13rem_minmax(0,1fr)_19rem]">
        <aside aria-label="Blocks" className={panel}>
          <h2 className="mb-1 font-bold">Blocks</h2>
          <p className="mb-3 text-xs text-muted">Drag onto the page, or click to add.</p>
          <ul className="grid grid-cols-2 gap-2 xl:grid-cols-1">
            {palette.map((type) => (
              <li key={type}>
                <button
                  type="button"
                  draggable
                  onDragStart={(e) => e.dataTransfer.setData("text/plain", `new:${type}`)}
                  onDragEnd={() => setDropAt(null)}
                  onClick={() => create(type, doc.sections.length)}
                  className="flex w-full cursor-grab items-center gap-2 rounded-xl border border-line bg-background px-3 py-2 text-left text-sm transition hover:border-primary active:scale-95"
                >
                  <span aria-hidden className="text-accent">{BLOCKS[type].icon}</span>
                  <span title={BLOCKS[type].description}>{BLOCKS[type].label}</span>
                </button>
              </li>
            ))}
          </ul>
        </aside>

        <div
          aria-label="Page canvas"
          onDragOver={(e) => {
            e.preventDefault();
            setDropAt(doc.sections.length);
          }}
          onDrop={(e) => drop(e, dropAt ?? doc.sections.length)}
          style={themeStyle(doc.theme)}
          className="min-h-96 overflow-hidden rounded-2xl border border-line"
        >
          {header?.(doc.meta)}
          {doc.sections.length === 0 && <p className="m-6 rounded-2xl border-2 border-dashed border-current/30 p-12 text-center">Drag a block here to start.</p>}
          {doc.sections.map((block, index) => (
            <div key={block.key}>
              {dropAt === index && dropLine}
              <div
                data-block
                onDragOver={(e) => hover(e, index)}
                onDrop={(e) => {
                  e.stopPropagation();
                  drop(e, dropAt ?? index);
                }}
                onClick={() => setSelected(block.key)}
                className={`group relative cursor-pointer outline-offset-[-3px] ${selected === block.key ? "outline-3 outline-accent outline-solid" : "hover:outline-2 hover:outline-accent/60 hover:outline-dashed"}`}
              >
                <div className="absolute top-2 right-2 z-10 flex gap-1 rounded-lg bg-black/85 p-1 text-white opacity-0 group-focus-within:opacity-100 group-hover:opacity-100 max-xl:opacity-100">
                  <button
                    type="button"
                    draggable
                    aria-label={`Drag ${BLOCKS[block.section_type].label}`}
                    onDragStart={(e) => {
                      e.dataTransfer.setData("text/plain", `move:${block.key}`);
                      e.dataTransfer.setDragImage(e.currentTarget.closest("[data-block]")!, 20, 20);
                    }}
                    onDragEnd={() => setDropAt(null)}
                    className="cursor-grab px-2"
                  >
                    ⠿
                  </button>
                  {(
                    [
                      ["Edit", "✎", () => setSelected(block.key)],
                      ["Move up", "↑", () => move(index, index - 1)],
                      ["Move down", "↓", () => move(index, index + 2)],
                      ["Duplicate", "⧉", () => setSections([...doc.sections.slice(0, index + 1), { ...block, key: newKey(), id: null as unknown as number }, ...doc.sections.slice(index + 1)])],
                      ["Delete", "✕", () => setSections(doc.sections.filter((other) => other.key !== block.key))],
                    ] as const
                  ).map(([label, icon, run]) => (
                    <button
                      key={label}
                      type="button"
                      aria-label={`${label}: ${BLOCKS[block.section_type].label}`}
                      title={label}
                      onClick={(e) => {
                        e.stopPropagation();
                        run();
                      }}
                      className="px-2 hover:text-accent"
                    >
                      {icon}
                    </button>
                  ))}
                </div>
                {/* Links inside the preview must not navigate away from the editor. */}
                <div className="pointer-events-none" inert>
                  <BlockView section={block} data={events} />
                </div>
              </div>
            </div>
          ))}
          {dropAt === doc.sections.length && dropLine}
        </div>

        <aside aria-label="Settings" className={panel}>
          {current ? (
            <>
              <Button small variant="ghost" onClick={() => setSelected(null)}>← Page settings</Button>
              <div className="mt-3">
                <Inspector uploadPath={uploadPath} section={current} onChange={(changes) => setSections(doc.sections.map((block) => (block.key === current.key ? { ...block, ...changes } : block)), current.key)} />
              </div>
            </>
          ) : (
            <div className="space-y-4">
              <h2 className="font-bold">Page settings</h2>
              <div>
                <p className="mb-2 text-sm font-medium">Ready-made themes</p>
                <div className="grid grid-cols-2 gap-2">
                  {PRESETS.map((preset) => (
                    <button key={preset.name} type="button" onClick={() => change({ ...doc, theme: preset.theme })} style={{ background: preset.theme.background_color, color: preset.theme.text_color }} className="rounded-xl border border-line p-3 text-left text-sm font-bold">
                      <span aria-hidden className="mb-2 flex gap-1">
                        {[preset.theme.primary_color, preset.theme.secondary_color, preset.theme.tertiary_color].map((colour, i) => <span key={i} className="size-4 rounded-full" style={{ background: colour }} />)}
                      </span>
                      {preset.name}
                    </button>
                  ))}
                </div>
              </div>
              <div className="grid grid-cols-3 gap-2">
                {COLOURS.map(([key, label]) => (
                  <label key={key} className="text-center text-xs">
                    <input type="color" value={(doc.theme[key] as string) ?? doc.theme.primary_color} onChange={(e) => change({ ...doc, theme: { ...doc.theme, [key]: e.target.value } }, key)} className="mb-1 h-9 w-full cursor-pointer rounded bg-transparent" />
                    {label}
                  </label>
                ))}
              </div>
              <Select label="Font" value={doc.theme.font} onChange={(e) => change({ ...doc, theme: { ...doc.theme, font: e.target.value as Theme["font"] } })}>
                {Object.keys(FONTS).map((font) => <option key={font} value={font}>{font[0].toUpperCase() + font.slice(1)}</option>)}
              </Select>
              {settings?.(doc.meta, (meta) => change({ ...doc, meta }, "settings"))}
              <p className="text-xs text-muted">Click a block on the page to edit its content.</p>
            </div>
          )}
        </aside>
      </div>
    </div>
  );
}
