"use client";

import { useParams } from "next/navigation";
import { EventForm } from "@/components/event-form";
import { Alert, Loading, PageTitle } from "@/components/ui";
import type { EventItem } from "@/lib/types";
import { useApi } from "@/lib/use-api";

export default function EditEventPage() {
  const { id } = useParams<{ id: string }>();
  const { data, error, loading, reload } = useApi<EventItem>(`/events/${id}/`);
  if (loading) return <Loading />;
  if (!data) return <Alert>{error}</Alert>;
  return (
    <>
      <PageTitle title={`Edit ${data.name}`} />
      <EventForm event={data} onSaved={reload} />
    </>
  );
}
