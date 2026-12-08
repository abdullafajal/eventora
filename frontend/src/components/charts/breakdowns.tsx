"use client";

import Link from "next/link";
import { useTooltip } from "@/components/charts/tooltip";
import type { Analytics } from "@/lib/types";

const COLOURS = ["bg-chart-1", "bg-chart-2", "bg-chart-3"];

/** Share of each ticket category as one stacked bar, with every value written out. */
export function TicketMix({ mix, total }: { mix: Analytics["ticket_mix"]; total: number }) {
  const tooltip = useTooltip();
  const colour = (item: Analytics["ticket_mix"][number], i: number) => (item.other ? "bg-chart-other" : COLOURS[i]);
  return (
    <>
      <p className="text-4xl font-extrabold">{total}</p>
      <div aria-hidden className="my-3 flex h-9 gap-0.5 overflow-hidden rounded-lg">
        {mix.map((item, i) =>
          item.count ? (
            <span
              key={item.name}
              className={colour(item, i)}
              style={{ width: `${(item.count / total) * 100}%` }}
              onPointerMove={(e) => tooltip.show(e, `${item.name} · ${item.count}`)}
              onPointerLeave={tooltip.hide}
            />
          ) : null,
        )}
      </div>
      <ul className="space-y-2">
        {mix.map((item, i) => (
          <li key={`${item.name}-${i}`} className="flex items-center gap-2.5">
            <span aria-hidden className={`size-3 shrink-0 rounded-sm ${colour(item, i)}`} />
            <span className="truncate">{item.name}</span>
            <b className="ml-auto whitespace-nowrap">
              {item.count} · {Math.round((item.count / total) * 100)}%
            </b>
          </li>
        ))}
      </ul>
      {tooltip.node}
    </>
  );
}

export function EventBars({ events }: { events: Analytics["by_event"] }) {
  const top = Math.max(...events.map((e) => e.count), 1);
  return (
    <ul>
      {events.map((event) => (
        <li key={event.event_id}>
          <Link href={`/dashboard/events/${event.event_id}`} title={`${event.name}: ${event.count} registrations`} className="grid grid-cols-[minmax(0,9rem)_1fr_3rem] items-center gap-3 rounded-lg py-2 hover:bg-surface-raised/50">
            <span className="truncate">{event.name}</span>
            <span className="h-3 rounded bg-text/5">
              <span className="block h-full rounded-r bg-chart-1 transition-[width] duration-300" style={{ width: `${(event.count / top) * 100}%` }} />
            </span>
            <b className="text-right">{event.count}</b>
          </Link>
        </li>
      ))}
    </ul>
  );
}
