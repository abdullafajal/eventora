"use client";

import Link from "next/link";
import { useState } from "react";
import { EventBars, TicketMix } from "@/components/charts/breakdowns";
import { Sparkline, TrendChart } from "@/components/charts/trend-chart";
import { Alert, Card, EmptyState, Loading, PageTitle, buttonClass } from "@/components/ui";
import { formatDate, formatDateTime } from "@/lib/format";
import type { Analytics, Dashboard, EventItem, Organization } from "@/lib/types";
import { useApi } from "@/lib/use-api";

const RANGES = [7, 30, 90];
const DATE_TONES = ["bg-secondary text-white", "bg-pink text-background", "bg-primary text-background"];

function Stat({ label, value, note, children }: { label: string; value: React.ReactNode; note: string; children?: React.ReactNode }) {
  return (
    <Card className="animate-rise">
      <p className="font-bold">{label}</p>
      <p className="text-5xl leading-tight font-extrabold">{value}</p>
      <p className="text-sm font-bold text-muted">{note}</p>
      {children}
    </Card>
  );
}

function Title({ title, children }: { title: string; children?: React.ReactNode }) {
  return (
    <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
      <h2 className="text-lg font-extrabold">{title}</h2>
      {children}
    </div>
  );
}

function EventRows({ events }: { events: EventItem[] }) {
  return (
    <ul className="divide-y divide-line">
      {events.map((event, i) => {
        const [day, month] = formatDate(event.date).split(" ");
        const status = event.status === "published" && event.registrations_closed ? "closed" : event.status;
        return (
          <li key={event.id}>
            <Link href={`/dashboard/events/${event.id}`} className="grid grid-cols-[3.5rem_minmax(0,1fr)_auto] items-center gap-3 rounded-xl py-2.5 hover:bg-surface-raised/50">
              <span className={`rounded-2xl py-1.5 text-center leading-tight font-extrabold ${DATE_TONES[i % 3]}`}>
                {day}
                <span className="block text-[11px] uppercase">{month}</span>
              </span>
              <span className="min-w-0">
                <span className="block truncate font-bold">{event.name}</span>
                <span className="text-sm text-muted">{event.registration_count} registered</span>
              </span>
              <span className={`rounded-full px-2.5 py-0.5 text-xs font-extrabold ${status === "published" ? "bg-primary text-background" : "bg-surface-raised"}`}>{status}</span>
            </Link>
          </li>
        );
      })}
    </ul>
  );
}

function Charts({ days, dashboard }: { days: number; dashboard: Dashboard }) {
  const { data, error } = useApi<Analytics>(`/dashboard/analytics/?days=${days}`);
  const [asTable, setAsTable] = useState(false);
  if (!data) return error ? <Alert>{error}</Alert> : <Loading label="Loading charts" />;

  const change = data.previous_total
    ? Math.round((data.total / data.previous_total - 1) * 100)
    : null;
  const comparison = change === null ? "" : ` · ${change >= 0 ? "▲" : "▼"} ${Math.abs(change)}%`;
  const filled = data.seats.total ? Math.round((data.seats.taken / data.seats.total) * 100) : 0;

  return (
    <>
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <Stat label="Total registrations" value={dashboard.total_registrations} note={`${data.total} in ${data.days} days${comparison}`}>
          <Sparkline values={data.daily.map((p) => p.count)} />
        </Stat>
        <Stat label="Total events" value={dashboard.total_events} note="Events created" />
        <Stat label="Active events" value={dashboard.active_events} note="Published and not over" />
        <Stat label="Seats filled" value={`${filled}%`} note={`${data.seats.taken} of ${data.seats.total} in upcoming events`}>
          <div className="mt-3 h-3 rounded bg-text/10">
            <div className="h-full rounded-r bg-text" style={{ width: `${filled}%` }} />
          </div>
        </Stat>
      </div>

      <div className="grid gap-4 xl:grid-cols-[1.8fr_1fr]">
        <Card className="min-w-0">
          <Title title="Registrations over time">
            <button type="button" onClick={() => setAsTable(!asTable)} className="text-sm font-extrabold text-primary underline">
              {asTable ? "Show chart" : "Show table"}
            </button>
          </Title>
          {asTable ? (
            <div className="max-h-60 overflow-y-auto">
              <table className="w-full text-left text-sm">
                <thead className="text-muted">
                  <tr><th className="py-1">Date</th><th>Registrations</th></tr>
                </thead>
                <tbody>
                  {data.daily.map((p) => (
                    <tr key={p.day} className="border-t border-line"><td className="py-1">{formatDate(p.day)}</td><td>{p.count}</td></tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            <TrendChart data={data.daily} />
          )}
        </Card>
        <Card className="min-w-0">
          <Title title="Ticket categories" />
          {data.total ? <TicketMix mix={data.ticket_mix} total={data.total} /> : <EmptyState title="No registrations in this period" />}
        </Card>
      </div>

      <div className="grid gap-4 xl:grid-cols-2">
        <Card className="min-w-0">
          <Title title="Registrations by event" />
          {data.by_event.length ? <EventBars events={data.by_event} /> : <EmptyState title="No registrations in this period" />}
        </Card>
        <Card className="min-w-0">
          <Title title="Upcoming events">
            <Link href="/dashboard/events" className="text-sm font-extrabold text-primary underline">View all</Link>
          </Title>
          {dashboard.upcoming_events.length ? (
            <EventRows events={dashboard.upcoming_events} />
          ) : (
            <EmptyState title="Nothing upcoming">Create an event to get started.</EmptyState>
          )}
        </Card>
      </div>
    </>
  );
}

export default function DashboardPage() {
  const [days, setDays] = useState(30);
  const { data, error, loading } = useApi<Dashboard>("/dashboard/");
  const organization = useApi<Organization>("/auth/me/");
  if (loading) return <Loading />;
  if (!data) return <Alert>{error}</Alert>;

  return (
    <>
      <PageTitle title="Overview">
        <Link href="/dashboard/events/new" className={buttonClass()}>+ New event</Link>
      </PageTitle>
      <p className="-mt-4 text-muted">{organization.data?.name}</p>
      <div role="group" aria-label="Chart period" className="flex flex-wrap gap-2">
        {RANGES.map((value) => (
          <button
            key={value}
            type="button"
            aria-pressed={days === value}
            onClick={() => setDays(value)}
            className="rounded-full border-2 border-line px-4 py-1.5 font-bold aria-pressed:border-text aria-pressed:bg-text aria-pressed:text-background"
          >
            {value} days
          </button>
        ))}
      </div>

      <Charts days={days} dashboard={data} />

      <div className="grid gap-4 xl:grid-cols-[1.8fr_1fr]">
        <Card className="min-w-0">
          <Title title="Recent registrations" />
          {data.recent_registrations.length ? (
            <div className="overflow-x-auto">
              <table className="w-full min-w-md text-left text-sm">
                <thead className="text-muted">
                  <tr><th className="py-2">Name</th><th>Event</th><th>Ticket</th><th>Registered</th></tr>
                </thead>
                <tbody>
                  {data.recent_registrations.map((item) => (
                    <tr key={item.code} className="border-t border-line">
                      <td className="py-2.5 font-bold">{item.full_name}</td>
                      <td>
                        <Link href={`/dashboard/events/${item.event_id}/participants`} className="underline">{item.event_name}</Link>
                      </td>
                      <td>{item.ticket_name}</td>
                      <td className="text-muted">{formatDateTime(item.created_at)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            <EmptyState title="No registrations yet">Publish an event and share its link.</EmptyState>
          )}
        </Card>
        <Card className="min-w-0">
          <Title title="Past events" />
          {data.past_events.length ? <EventRows events={data.past_events} /> : <EmptyState title="No past events yet" />}
        </Card>
      </div>
    </>
  );
}
