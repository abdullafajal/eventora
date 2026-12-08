import type { Metadata } from "next";
import { EventPage } from "@/components/event-page";
import { serverGet } from "@/lib/server-api";
import type { PublicEvent } from "@/lib/types";

type Props = { params: Promise<{ slug: string }> };

async function load({ params }: Props): Promise<PublicEvent> {
  const { slug } = await params;
  return serverGet<PublicEvent>(`/public/events/${encodeURIComponent(slug)}/`);
}

export async function generateMetadata(props: Props): Promise<Metadata> {
  const event = await load(props);
  return { title: event.name, description: event.description.slice(0, 160) };
}

export default async function PublicEventPage(props: Props) {
  return <EventPage event={await load(props)} />;
}
