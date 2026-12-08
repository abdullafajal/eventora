import Link from "next/link";
import { Badge } from "@/components/ui";
import { formatDate, formatTime } from "@/lib/format";
import type { EventItem } from "@/lib/types";

export function StatusBadge({ event }: { event: EventItem }) {
  const label =
    event.status === "published" && event.registrations_closed ? "registrations closed" : event.status;
  return <Badge>{label}</Badge>;
}

export function EventList({ events }: { events: EventItem[] }) {
  return (
    <ul className="space-y-2">
      {events.map((event) => (
        <li key={event.id}>
          <Link
            href={`/dashboard/events/${event.id}`}
            className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-line px-4 py-3 transition hover:-translate-y-0.5 hover:bg-surface"
          >
            <span>
              <span className="block font-semibold">{event.name}</span>
              <span className="text-sm text-muted">
                {formatDate(event.date)}, {formatTime(event.start_time)} · {event.registration_count} registered
              </span>
            </span>
            <StatusBadge event={event} />
          </Link>
        </li>
      ))}
    </ul>
  );
}
