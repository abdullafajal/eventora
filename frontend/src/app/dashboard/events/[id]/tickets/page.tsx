"use client";

import { useParams } from "next/navigation";
import { useState } from "react";
import { Alert, Button, Card, ConfirmDialog, Dialog, EmptyState, Input, Loading, PageTitle } from "@/components/ui";
import { api, ApiError, errorText, type FieldErrors, messageOf } from "@/lib/api";
import type { Ticket } from "@/lib/types";
import { useApi } from "@/lib/use-api";

export default function TicketsPage() {
  const { id } = useParams<{ id: string }>();
  const base = `/events/${id}/tickets/`;
  const { data, error, loading, reload } = useApi<Ticket[]>(base);
  const [editing, setEditing] = useState<Ticket | "new" | null>(null);
  const [removing, setRemoving] = useState<Ticket | null>(null);
  const [errors, setErrors] = useState<FieldErrors>({});
  const [failure, setFailure] = useState("");
  const [busy, setBusy] = useState(false);

  function close() {
    setEditing(null);
    setRemoving(null);
    setErrors({});
    setFailure("");
  }

  async function run(work: () => Promise<unknown>) {
    setBusy(true);
    setFailure("");
    setErrors({});
    try {
      await work();
      close();
      reload();
    } catch (reason) {
      setFailure(messageOf(reason));
      if (reason instanceof ApiError) setErrors(reason.errors);
      setRemoving(null);
    } finally {
      setBusy(false);
    }
  }

  function save(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const body = Object.fromEntries(new FormData(event.currentTarget));
    run(() =>
      editing === "new" ? api.post(base, body) : api.patch(`${base}${(editing as Ticket).id}/`, body),
    );
  }

  if (loading) return <Loading />;
  const current = editing === "new" ? null : editing;

  return (
    <>
      <PageTitle title="Ticket categories">
        <Button onClick={() => setEditing("new")}>Add category</Button>
      </PageTitle>
      <p className="text-sm text-muted">
        Registration dates and the overall limit are under Details.
      </p>
      <Alert>{error || (!editing && failure)}</Alert>
      {data?.length === 0 && (
        <EmptyState title="No ticket categories yet">For example: General, Student Pass, VIP.</EmptyState>
      )}
      <div className="grid gap-3 sm:grid-cols-2">
        {data?.map((ticket) => (
          <Card key={ticket.id} className="animate-rise">
            <h2 className="font-bold">{ticket.name}</h2>
            <p className="text-sm text-muted">{ticket.description}</p>
            <p className="mt-2 text-sm">{ticket.sold} registered · {ticket.remaining} of {ticket.quantity} left</p>
            <div className="mt-3 flex gap-2">
              <Button small variant="secondary" onClick={() => setEditing(ticket)}>Edit</Button>
              <Button small variant="danger" onClick={() => setRemoving(ticket)}>Delete</Button>
            </div>
          </Card>
        ))}
      </div>

      <Dialog title={current ? "Edit category" : "New category"} open={editing !== null} onClose={close}>
        <form
          onSubmit={save}
          onChange={() => {
            setErrors({});
            setFailure("");
          }}
          className="space-y-4"
        >
          <Alert>{failure}</Alert>
          <Input label="Name" name="name" defaultValue={current?.name} maxLength={80} required error={errorText(errors.name)} />
          <Input label="Description" name="description" defaultValue={current?.description} maxLength={300} error={errorText(errors.description)} />
          <Input label="Number of seats" name="quantity" type="number" min={1} defaultValue={current?.quantity ?? 100} required error={errorText(errors.quantity)} />
          <div className="flex justify-end gap-2">
            <Button variant="secondary" onClick={close}>Close</Button>
            <Button type="submit" busy={busy}>Save</Button>
          </div>
        </form>
      </Dialog>
      <ConfirmDialog
        open={removing !== null}
        title={`Delete ${removing?.name}?`}
        message="Categories with registrations cannot be deleted."
        confirmLabel="Delete"
        busy={busy}
        onClose={close}
        onConfirm={() => run(() => api.delete(`${base}${removing!.id}/`))}
      />
    </>
  );
}
