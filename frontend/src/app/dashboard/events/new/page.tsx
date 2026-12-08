"use client";

import { useRouter } from "next/navigation";
import { EventForm } from "@/components/event-form";
import { PageTitle } from "@/components/ui";

export default function NewEventPage() {
  const router = useRouter();
  return (
    <>
      <PageTitle title="Create event" />
      <EventForm onSaved={(event) => router.push(`/dashboard/events/${event.id}/page-builder`)} />
    </>
  );
}
