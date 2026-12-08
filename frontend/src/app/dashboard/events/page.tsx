"use client";

import Link from "next/link";
import { useState } from "react";
import { EventList } from "@/components/event-list";
import { Alert, Button, EmptyState, Input, Loading, PageTitle, Select, buttonClass } from "@/components/ui";
import type { EventItem, Paginated } from "@/lib/types";
import { useApi } from "@/lib/use-api";

export default function EventsPage() {
  const [search, setSearch] = useState("");
  const [when, setWhen] = useState("");
  const [page, setPage] = useState(1);
  const query = new URLSearchParams({ search, when, page: String(page) });
  const { data, error, loading } = useApi<Paginated<EventItem>>(`/events/?${query}`);

  return (
    <>
      <PageTitle title="Events">
        <Link href="/dashboard/events/new" className={buttonClass()}>
          Create event
        </Link>
      </PageTitle>
      <div className="grid gap-3 sm:grid-cols-[1fr_12rem]">
        <Input label="Search by name" value={search} onChange={(e) => { setSearch(e.target.value); setPage(1); }} />
        <Select label="When" value={when} onChange={(e) => { setWhen(e.target.value); setPage(1); }}>
          <option value="">All</option>
          <option value="upcoming">Upcoming</option>
          <option value="past">Past</option>
        </Select>
      </div>
      <Alert>{error}</Alert>
      {loading && <Loading />}
      {data && data.results.length === 0 && <EmptyState title="No events found" />}
      {data && <EventList events={data.results} />}
      {data && (data.previous || data.next) && (
        <div className="flex justify-center gap-2">
          <Button variant="secondary" disabled={!data.previous} onClick={() => setPage(page - 1)}>Previous</Button>
          <Button variant="secondary" disabled={!data.next} onClick={() => setPage(page + 1)}>Next</Button>
        </div>
      )}
    </>
  );
}
