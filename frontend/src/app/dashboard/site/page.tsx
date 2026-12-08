"use client";

import { Builder } from "@/components/builder/builder";
import { Alert, Loading, PageTitle, buttonClass } from "@/components/ui";
import { api } from "@/lib/api";
import { SITE_BLOCKS } from "@/lib/blocks";
import { siteUrl } from "@/lib/tenant";
import type { Organization, OrganizationSite, SiteDocument } from "@/lib/types";
import { useApi } from "@/lib/use-api";

function Editor({ slug }: { slug: string }) {
  const design = useApi<SiteDocument>("/site/");
  const live = useApi<OrganizationSite>(`/public/organizations/${slug}/`);
  if (design.loading || live.loading) return <Loading label="Opening the builder" />;
  if (!design.data) return <Alert>{design.error}</Alert>;

  return (
    <Builder
      initial={{ ...design.data, meta: null }}
      palette={SITE_BLOCKS}
      uploadPath="/site/images/"
      events={live.data ?? undefined}
      onSave={async ({ theme, sections }) => {
        const saved = await api.put<SiteDocument>("/site/", { theme, sections });
        return { ...saved, meta: null };
      }}
    />
  );
}

export default function SiteBuilderPage() {
  const { data, error } = useApi<Organization>("/auth/me/");
  if (!data) return error ? <Alert>{error}</Alert> : <Loading />;
  return (
    <>
      <PageTitle title="Site builder">
        <a href={siteUrl(data.slug)} target="_blank" className={buttonClass("secondary")}>Visit site</a>
      </PageTitle>
      <Editor slug={data.slug} />
    </>
  );
}
