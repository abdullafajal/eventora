import Link from "next/link";
import { Ring } from "@/components/ring";
import { formatDate, formatTime } from "@/lib/format";
import { serverGet } from "@/lib/server-api";
import type { Confirmation } from "@/lib/types";

export const metadata = { title: "Registration confirmed", robots: { index: false } };

export default async function ConfirmationPage({ params }: { params: Promise<{ code: string }> }) {
  const { code } = await params;
  const data = await serverGet<Confirmation>(`/public/registrations/${encodeURIComponent(code)}/`);
  const rows = [
    ["Name", data.full_name],
    ["Ticket", data.ticket_name],
    ["Date", `${formatDate(data.date)}, ${formatTime(data.start_time)}`],
    ["Venue", data.mode === "online" ? "Online" : data.venue],
  ];
  return (
    <main className="relative isolate mx-auto flex min-h-screen max-w-md flex-col justify-center gap-5 px-4 py-10 text-center">
      <Ring className="-top-24 -right-40 -z-10 size-80 opacity-50" />
      <p aria-hidden className="mx-auto flex size-16 animate-rise items-center justify-center rounded-full bg-primary text-3xl font-black text-background">✓</p>
      <h1 className="text-3xl font-extrabold uppercase">You are registered for {data.event_name}</h1>
      <p className="text-muted">A confirmation email is on its way.</p>
      <div className="-rotate-1 rounded-[28px] bg-primary p-7 text-left text-background shadow-2xl">
        <p className="text-sm font-bold">Registration ID</p>
        <p className="font-mono text-3xl font-black">{data.code}</p>
        <dl className="mt-4 space-y-2 border-t-2 border-dashed border-current/40 pt-4 font-semibold">
          {rows.map(([label, value]) => (
            <div key={label} className="flex justify-between gap-4">
              <dt className="opacity-70">{label}</dt>
              <dd className="text-right">{value}</dd>
            </div>
          ))}
        </dl>
      </div>
      <Link href={`/event/${data.event_slug}`} className="text-accent underline">Back to the event page</Link>
    </main>
  );
}
