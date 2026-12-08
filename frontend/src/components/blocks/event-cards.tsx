/* eslint-disable @next/next/no-img-element -- uploads are served by the API, any size. */
import { formatDate } from "@/lib/format";
import type { EventCard } from "@/lib/types";

const TONES = ["secondary", "tertiary", "primary"] as const;

function seats(event: EventCard): string {
  if (event.registration_state === "open") return `${event.seats_remaining} seats left`;
  if (event.registration_state === "full") return "Sold out";
  if (event.registration_state === "not_started") return "Opens soon";
  return "Registration closed";
}

export function EventCards({ events, past }: { events: EventCard[]; past?: boolean }) {
  return (
    <ul className="grid gap-5 text-left @xl:grid-cols-2 @4xl:grid-cols-3">
      {events.map((event, i) => {
        const tone = TONES[i % TONES.length];
        return (
          <li key={event.slug}>
            <a
              href={`/event/${event.slug}`}
              className="group flex h-full flex-col overflow-hidden rounded-[30px] transition duration-200 hover:-translate-y-1 hover:-rotate-1"
              style={{ background: `var(--event-${tone})`, color: `var(--event-on-${tone})` }}
            >
              {event.banner && <img src={event.banner} alt="" className="aspect-video w-full object-cover" />}
              <div className="flex min-h-52 flex-1 flex-col justify-end p-6">
                <p className="text-xs font-extrabold tracking-widest uppercase">{event.category}</p>
                <h3 className="mt-1 text-3xl leading-tight font-extrabold">{event.name}</h3>
                <p className="mt-2 text-sm font-semibold">
                  {formatDate(event.date)} · {event.start_time} · {event.mode === "online" ? "Online" : event.venue}
                </p>
                <p className="mt-4 flex justify-between border-t-2 border-dashed border-current/40 pt-3 text-sm font-extrabold">
                  <span>{past ? "Completed" : seats(event)}</span>
                  <span className="transition group-hover:translate-x-1">View →</span>
                </p>
              </div>
            </a>
          </li>
        );
      })}
    </ul>
  );
}
