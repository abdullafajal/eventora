/* eslint-disable @next/next/no-img-element -- uploads are served by the API, any size. */
import { BlockView } from "@/components/blocks/block-view";
import { RegistrationForm } from "@/components/registration-form";
import { formatDate } from "@/lib/format";
import { siteUrl } from "@/lib/tenant";
import { themeStyle } from "@/lib/theme";
import type { PublicEvent } from "@/lib/types";

const CLOSED: Record<string, string> = {
  not_published: "This event is not published yet.",
  cancelled: "This event has been cancelled.",
  closed: "Registrations are closed.",
  not_started: "Registration has not opened yet.",
  ended: "Registration has ended.",
  no_tickets: "No tickets are available yet.",
  full: "All seats are taken.",
};

export function EventPage({ event, preview }: { event: PublicEvent; preview?: boolean }) {
  const { page } = event;
  const spotlight = page.template === "spotlight";
  const open = event.registration_state === "open";

  const heading = (
    <div className={spotlight ? "text-left" : "text-center"}>
      {event.logo && <img src={event.logo} alt="" className={`mb-4 size-20 rounded-2xl object-cover ${spotlight ? "" : "mx-auto"}`} />}
      <p className="text-sm font-semibold tracking-widest uppercase opacity-80">
        {event.category} ·{" "}
        <a href={siteUrl(event.organization_slug)} className="underline-offset-4 hover:underline">{event.organization}</a>
      </p>
      <h1 className="mt-2 text-5xl font-extrabold tracking-tight text-balance uppercase sm:text-7xl">{page.headline}</h1>
      {page.subheadline && <p className="mt-3 text-lg opacity-90">{page.subheadline}</p>}
      <p className="mt-4 font-semibold">
        {formatDate(event.date)} · {event.start_time} to {event.end_time} · {event.mode === "online" ? "Online" : event.venue}
      </p>
      <a href="#register" className="mt-6 inline-block rounded-lg px-6 py-3 font-bold" style={{ background: "var(--event-primary)", color: "var(--event-on-primary)" }}>
        {open ? `Register · ${event.seats_remaining} seats left` : CLOSED[event.registration_state]}
      </a>
    </div>
  );

  return (
    <div style={themeStyle(page.theme)} className="min-h-screen overflow-x-hidden">
      {spotlight ? (
        <header className="relative flex min-h-[70vh] items-end overflow-hidden">
          {event.banner && <img src={event.banner} alt="" className="absolute inset-0 size-full object-cover" />}
          <div className="relative w-full px-4 pt-40 pb-10" style={{ background: `linear-gradient(transparent, ${page.theme.background_color} 55%)` }}>
            <div className="mx-auto max-w-5xl">{heading}</div>
          </div>
        </header>
      ) : (
        <header className="mx-auto max-w-4xl px-4 pt-8">
          {event.banner && <img src={event.banner} alt="" className="mb-8 max-h-96 w-full rounded-2xl object-cover" />}
          {heading}
        </header>
      )}

      <main className="py-8">
        {page.highlights.length > 0 && (
          <ul className="mx-auto grid max-w-5xl gap-3 px-5 py-4 sm:grid-cols-3">
            {page.highlights.map((text, i) => (
              <li key={i} className="rounded-xl border-t-4 bg-current/5 p-4 font-semibold" style={{ borderColor: "var(--event-primary)" }}>{text}</li>
            ))}
          </ul>
        )}
        {page.sections.map((section) => (
          <BlockView key={section.id} section={section} />
        ))}
        <section id="register" className="mx-auto my-8 max-w-3xl scroll-mt-6 rounded-[30px] border-2 border-current/20 p-5 sm:p-8">
          <h2 className="mb-4 text-2xl font-bold">Register</h2>
          {open || (preview && event.registration_state === "not_published") ? (
            <RegistrationForm event={event} preview={preview} />
          ) : (
            <p role="status">{CLOSED[event.registration_state]}</p>
          )}
        </section>
      </main>

      <footer className="border-t border-current/15 px-4 py-6 text-center text-sm opacity-80">
        Organized by {event.organizer_name} · {event.contact_email} · {event.contact_phone}
      </footer>
    </div>
  );
}
