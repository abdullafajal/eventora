"use client";

import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { useState } from "react";
import { StatusBadge } from "@/components/event-list";
import { Alert, Button, Card, ConfirmDialog, EmptyState, Loading, PageTitle, buttonClass } from "@/components/ui";
import { api, messageOf } from "@/lib/api";
import { formatDate } from "@/lib/format";
import type { EventItem, Stats } from "@/lib/types";
import { useApi } from "@/lib/use-api";

export default function EventOverviewPage() {
  const { id } = useParams<{ id: string }>();
  const router = useRouter();
  const event = useApi<EventItem>(`/events/${id}/`);
  const stats = useApi<Stats>(`/events/${id}/stats/`);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState("");
  const [confirm, setConfirm] = useState<"cancel" | "delete" | null>(null);
  const [copied, setCopied] = useState(false);

  if (event.loading || stats.loading) return <Loading />;
  if (!event.data || !stats.data) return <Alert>{event.error || stats.error}</Alert>;
  const item = event.data;
  const publicPath = `/event/${item.slug}`;

  async function run(action: string) {
    setBusy(action);
    setError("");
    try {
      if (action === "delete") {
        await api.delete(`/events/${id}/`);
        router.replace("/dashboard/events");
        return;
      }
      await api.post(`/events/${id}/${action}/`);
      event.reload();
      stats.reload();
    } catch (reason) {
      setError(messageOf(reason));
    }
    setBusy("");
    setConfirm(null);
  }

  const action = (name: string, label: string, variant: "primary" | "secondary" | "danger" = "secondary") => (
    <Button variant={variant} busy={busy === name} onClick={() => run(name)}>{label}</Button>
  );
  const peak = Math.max(1, ...stats.data.over_time.map((row) => row.count));

  return (
    <>
      <PageTitle title={item.name}>
        <StatusBadge event={item} />
      </PageTitle>
      <p className="text-muted">{formatDate(item.date)} · {item.mode === "online" ? "Online" : item.venue}</p>
      <Alert>{error}</Alert>

      <Card>
        <div className="flex flex-wrap gap-2">
          {item.status === "draft" && action("publish", "Publish", "primary")}
          {item.status === "published" && action("unpublish", "Unpublish")}
          {item.status !== "cancelled" &&
            (item.registrations_closed
              ? action("reopen-registrations", "Reopen registrations")
              : action("close-registrations", "Close registrations"))}
          {item.status !== "cancelled" && (
            <Button variant="danger" onClick={() => setConfirm("cancel")}>Cancel event</Button>
          )}
          <Button variant="danger" onClick={() => setConfirm("delete")}>Delete event</Button>
        </div>
        {item.status === "draft" ? (
          <p className="mt-3 text-sm text-muted">Draft: only you can see it. Add a ticket category, then publish.</p>
        ) : (
          <div className="mt-3 flex flex-wrap items-center gap-2 text-sm">
            <span className="text-muted">Public link:</span>
            <Link href={publicPath} target="_blank" className="break-all text-accent underline">{publicPath}</Link>
            <Button
              small
              variant="ghost"
              onClick={async () => {
                await navigator.clipboard.writeText(`${window.location.origin}${publicPath}`);
                setCopied(true);
              }}
            >
              {copied ? "Copied" : "Copy"}
            </Button>
          </div>
        )}
      </Card>

      <div className="grid gap-3 sm:grid-cols-2">
        <div className="rounded-[28px] bg-secondary p-6 text-white">
          <p className="text-6xl font-extrabold">{stats.data.total_registrations}</p>
          <p className="font-bold">Total registrations</p>
        </div>
        <div className="rounded-[28px] bg-primary p-6 text-background">
          <p className="text-6xl font-extrabold">{stats.data.seats_remaining}</p>
          <p className="font-bold">Seats remaining</p>
        </div>
      </div>

      <Card>
        <h2 className="mb-4 text-xl font-extrabold">Per ticket category</h2>
        {stats.data.tickets.length ? (
          <ul className="space-y-3">
            {stats.data.tickets.map((ticket) => (
              <li key={ticket.id}>
                <div className="flex justify-between text-sm">
                  <span>{ticket.name}</span>
                  <span className="text-muted">{ticket.sold} of {ticket.quantity} · {ticket.remaining} left</span>
                </div>
                <progress className="h-2 w-full accent-primary" max={ticket.quantity} value={ticket.sold} aria-label={`${ticket.name} seats taken`} />
              </li>
            ))}
          </ul>
        ) : (
          <EmptyState title="No ticket categories">
            <Link href={`/dashboard/events/${id}/tickets`} className={buttonClass("secondary", true)}>Add tickets</Link>
          </EmptyState>
        )}
      </Card>

      <Card>
        <h2 className="mb-4 text-xl font-extrabold">Registrations over time</h2>
        {stats.data.over_time.length ? (
          <ul className="space-y-1.5">
            {stats.data.over_time.map((row) => (
              <li key={row.day} className="grid grid-cols-[7rem_1fr_2.5rem] items-center gap-2 text-sm">
                <span className="text-muted">{formatDate(row.day)}</span>
                <span className="h-3 rounded bg-primary" style={{ width: `${(row.count / peak) * 100}%` }} />
                <span className="text-right">{row.count}</span>
              </li>
            ))}
          </ul>
        ) : (
          <EmptyState title="No registrations yet" />
        )}
      </Card>

      <ConfirmDialog
        open={confirm !== null}
        title={confirm === "delete" ? "Delete this event?" : "Cancel this event?"}
        message={
          confirm === "delete"
            ? "The event, its public page and its participant list will be hidden from you and visitors."
            : "Visitors will see that the event is cancelled. This cannot be undone."
        }
        confirmLabel={confirm === "delete" ? "Delete" : "Cancel event"}
        busy={busy === confirm}
        onConfirm={() => confirm && run(confirm)}
        onClose={() => setConfirm(null)}
      />
    </>
  );
}
