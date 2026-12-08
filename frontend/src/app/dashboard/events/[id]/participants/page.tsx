"use client";

import { useParams } from "next/navigation";
import { useState } from "react";
import { Alert, Button, Dialog, EmptyState, Input, Loading, PageTitle, Select } from "@/components/ui";
import { api, messageOf } from "@/lib/api";
import { formatDateTime } from "@/lib/format";
import type { Paginated, Participant, ParticipantDetail, Ticket } from "@/lib/types";
import { useApi } from "@/lib/use-api";

export default function ParticipantsPage() {
  const { id } = useParams<{ id: string }>();
  const [filters, setFilters] = useState({ search: "", ticket_id: "", date_from: "", date_to: "" });
  const [page, setPage] = useState(1);
  const [selected, setSelected] = useState<number | null>(null);
  const [failure, setFailure] = useState("");
  const [exporting, setExporting] = useState(false);

  const query = new URLSearchParams(Object.entries(filters).filter(([, value]) => value));
  const base = `/events/${id}/registrations/`;
  const tickets = useApi<Ticket[]>(`/events/${id}/tickets/`);
  const { data, error, loading } = useApi<Paginated<Participant>>(`${base}?${query}&page=${page}`);

  const filter = (name: keyof typeof filters) => ({
    value: filters[name],
    onChange: (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => {
      setFilters({ ...filters, [name]: e.target.value });
      setPage(1);
    },
  });

  async function exportCsv() {
    setExporting(true);
    setFailure("");
    try {
      await api.download(`${base}export/?${query}`, "participants.csv");
    } catch (reason) {
      setFailure(messageOf(reason));
    } finally {
      setExporting(false);
    }
  }

  return (
    <>
      <PageTitle title="Participants">
        <Button busy={exporting} onClick={exportCsv}>Export CSV</Button>
      </PageTitle>
      <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
        <Input label="Search name, email or phone" {...filter("search")} maxLength={100} />
        <Select label="Ticket category" {...filter("ticket_id")}>
          <option value="">All</option>
          {tickets.data?.map((ticket) => <option key={ticket.id} value={ticket.id}>{ticket.name}</option>)}
        </Select>
        <Input label="Registered from" type="date" {...filter("date_from")} />
        <Input label="Registered to" type="date" {...filter("date_to")} />
      </div>
      <Alert>{error || failure}</Alert>
      {loading && <Loading />}
      {data?.results.length === 0 && <EmptyState title="No participants match">Change the filters or share your public link.</EmptyState>}
      {data && data.results.length > 0 && (
        <>
          <p className="text-sm text-muted">{data.count} participant(s)</p>
          <div className="overflow-x-auto rounded-xl border border-line">
            <table className="w-full min-w-xl text-left text-sm">
              <thead className="bg-surface text-muted">
                <tr>
                  {["Name", "Email", "Phone", "Ticket", "Registered", ""].map((label) => (
                    <th key={label} className="px-3 py-2 font-medium">{label}</th>
                  ))}
                </tr>
              </thead>
              <tbody className="divide-y divide-line">
                {data.results.map((person) => (
                  <tr key={person.id}>
                    <td className="px-3 py-2 font-medium">{person.full_name}</td>
                    <td className="px-3 py-2">{person.email}</td>
                    <td className="px-3 py-2">{person.phone}</td>
                    <td className="px-3 py-2">{person.ticket_name}</td>
                    <td className="px-3 py-2 text-muted">{formatDateTime(person.created_at)}</td>
                    <td className="px-3 py-2"><Button small variant="secondary" onClick={() => setSelected(person.id)}>View</Button></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <div className="flex justify-center gap-2">
            <Button variant="secondary" disabled={!data.previous} onClick={() => setPage(page - 1)}>Previous</Button>
            <Button variant="secondary" disabled={!data.next} onClick={() => setPage(page + 1)}>Next</Button>
          </div>
        </>
      )}
      <Dialog title="Participant details" open={selected !== null} onClose={() => setSelected(null)}>
        {selected !== null && <Details path={`${base}${selected}/`} />}
        <div className="mt-5 flex justify-end">
          <Button variant="secondary" onClick={() => setSelected(null)}>Close</Button>
        </div>
      </Dialog>
    </>
  );
}

function Details({ path }: { path: string }) {
  const { data, error, loading } = useApi<ParticipantDetail>(path);
  if (loading) return <Loading />;
  if (!data) return <Alert>{error}</Alert>;
  const rows: [string, string][] = [
    ["Registration ID", data.code],
    ["Ticket", data.ticket_name],
    ["Registered", formatDateTime(data.created_at)],
    ...data.answers.map((a): [string, string] => [a.label, Array.isArray(a.value) ? a.value.join(", ") : String(a.value ?? "—")]),
  ];
  return (
    <dl className="max-h-[60vh] space-y-3 overflow-y-auto">
      {rows.map(([label, value], i) => (
        <div key={i}>
          <dt className="text-xs text-muted">{label}</dt>
          <dd className="break-words">{value}</dd>
        </div>
      ))}
    </dl>
  );
}
