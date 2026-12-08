"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { Builder } from "@/components/builder/builder";
import { Alert, Input, Loading, PageTitle, Select, Textarea, buttonClass } from "@/components/ui";
import { api } from "@/lib/api";
import { EVENT_BLOCKS } from "@/lib/blocks";
import type { LandingPage } from "@/lib/types";
import { useApi } from "@/lib/use-api";

type Meta = Pick<LandingPage, "template" | "headline" | "subheadline"> & { highlights: string };

const toDocument = ({ theme, sections, template, headline, subheadline, highlights }: LandingPage) => ({
  theme,
  sections,
  meta: { template, headline, subheadline, highlights: highlights.join("\n") },
});

export default function PageBuilderPage() {
  const { id } = useParams<{ id: string }>();
  const { data, error, loading } = useApi<LandingPage>(`/events/${id}/page/`);
  if (loading) return <Loading label="Opening the builder" />;
  if (!data) return <Alert>{error}</Alert>;

  return (
    <>
      <PageTitle title="Landing page builder">
        <Link href={`/dashboard/events/${id}/preview`} className={buttonClass("secondary")}>Preview</Link>
        <Link href={`/dashboard/events/${id}/form`} className={buttonClass()}>Next: form</Link>
      </PageTitle>
      <Builder<Meta>
        initial={toDocument(data)}
        palette={EVENT_BLOCKS}
        uploadPath={`/events/${id}/page/images/`}
        onSave={async ({ theme, sections, meta }) => {
          const saved = await api.put<LandingPage>(`/events/${id}/page/document/`, {
            ...meta,
            highlights: meta.highlights.split("\n").map((line) => line.trim()).filter(Boolean),
            theme,
            sections,
          });
          return toDocument(saved);
        }}
        header={(meta) => (
          <div className="px-5 py-12 text-center">
            <h1 className="text-5xl font-extrabold tracking-tight uppercase">{meta.headline}</h1>
            <p className="mt-2 text-lg opacity-90">{meta.subheadline}</p>
            <p className="mt-3 text-xs opacity-60">Date, venue, banner and the register button are added automatically.</p>
          </div>
        )}
        settings={(meta, change) => (
          <div className="space-y-3 border-t border-line pt-4">
            <Select label="Header layout" value={meta.template} onChange={(e) => change({ ...meta, template: e.target.value as Meta["template"] })}>
              <option value="classic">Classic (centered)</option>
              <option value="spotlight">Spotlight (full banner)</option>
            </Select>
            <Input label="Headline" value={meta.headline} maxLength={150} required onChange={(e) => change({ ...meta, headline: e.target.value })} />
            <Input label="Subheadline" value={meta.subheadline} maxLength={300} onChange={(e) => change({ ...meta, subheadline: e.target.value })} />
            <Textarea label="Highlights (one per line, up to 10)" value={meta.highlights} onChange={(e) => change({ ...meta, highlights: e.target.value })} />
          </div>
        )}
      />
    </>
  );
}
