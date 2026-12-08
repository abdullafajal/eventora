/* eslint-disable @next/next/no-img-element -- uploads are served by the API, any size. */
import type { Metadata } from "next";
import { BlockView } from "@/components/blocks/block-view";
import { Reveal } from "@/components/reveal";
import { serverGet } from "@/lib/server-api";
import { SITE_NAME } from "@/lib/site";
import { rootUrl } from "@/lib/tenant";
import { themeStyle } from "@/lib/theme";
import type { OrganizationSite } from "@/lib/types";

type Props = { params: Promise<{ slug: string }> };

async function load({ params }: Props): Promise<OrganizationSite> {
  const { slug } = await params;
  return serverGet<OrganizationSite>(`/public/organizations/${encodeURIComponent(slug)}/`);
}

export async function generateMetadata(props: Props): Promise<Metadata> {
  const site = await load(props);
  return { title: `${site.name} · Events`, description: site.description.slice(0, 160) };
}

export default async function OrganizationSitePage(props: Props) {
  const site = await load(props);
  const hasEvents = site.sections.some((section) => section.section_type === "events");
  return (
    <div style={themeStyle(site.theme)} className="min-h-screen overflow-x-hidden">
      <header className="mx-auto flex max-w-7xl items-center gap-3 px-5 py-5">
        {site.logo ? (
          <img src={site.logo} alt="" className="size-11 rounded-2xl object-cover" />
        ) : (
          <span aria-hidden className="grid size-11 place-items-center rounded-2xl text-xl font-black" style={{ background: "var(--event-primary)", color: "var(--event-on-primary)" }}>
            {site.name.slice(0, 1).toUpperCase()}
          </span>
        )}
        <span className="mr-auto text-xl font-extrabold">{site.name}</span>
        {hasEvents && (
          <a href="#events" className="rounded-full px-5 py-2.5 font-extrabold" style={{ background: "var(--event-primary)", color: "var(--event-on-primary)" }}>
            Events
          </a>
        )}
      </header>
      <main>
        {site.sections.map((section, i) => {
          const block = <BlockView section={section} data={site} />;
          // The strip moves with scrolling already, and the first block shows at once.
          return i === 0 || section.section_type === "band" ? (
            <div key={i}>{block}</div>
          ) : (
            <Reveal key={i}>{block}</Reveal>
          );
        })}
      </main>
      <footer className="border-t-2 border-current/15 px-4 py-8 text-center text-sm">
        {site.name} · Powered by <a href={rootUrl()} className="font-bold underline">{SITE_NAME}</a>
      </footer>
    </div>
  );
}
