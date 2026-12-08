"use client";

import { useParams } from "next/navigation";
import { EventPage } from "@/components/event-page";
import { Alert, Loading } from "@/components/ui";
import type { PublicEvent } from "@/lib/types";
import { useApi } from "@/lib/use-api";

export default function PreviewPage() {
  const { id } = useParams<{ id: string }>();
  const { data, error, loading } = useApi<PublicEvent>(`/events/${id}/preview/`);
  if (loading) return <Loading label="Building preview" />;
  if (!data) return <Alert>{error}</Alert>;
  return (
    <div className="overflow-hidden rounded-2xl border border-line">
      <EventPage event={data} preview />
    </div>
  );
}
