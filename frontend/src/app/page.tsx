import Link from "next/link";
import { Reveal } from "@/components/reveal";
import { ScrollSlide } from "@/components/scroll-slide";
import { PUBLIC_DOMAIN, SITE_NAME } from "@/lib/site";
import { PRESETS, themeStyle } from "@/lib/theme";

const STEPS = [
  ["01", "Build your page", "Drag blocks onto your event page and your own site. No code."],
  ["02", "Ask what you need", "A custom form with nine field types and your own options."],
  ["03", "Limit the seats", "Ticket categories, quantities and dates. Never overbook."],
  ["04", "Run the day", "Search participants, open every answer, export to CSV."],
] as const;

/** Only what the product really does today. */
const FEATURES = [
  {
    title: "Drag-and-drop builder",
    colour: "secondary",
    points: ["13 ready-made blocks", "4 themes, your own colours and fonts", "Images, gallery and video", "Undo and preview"],
  },
  {
    title: "Your own site",
    colour: "tertiary",
    points: ["A subdomain for your organization", "Upcoming and past events listed", "Your logo and story", "A readable link for every event"],
  },
  {
    title: "Registration forms",
    colour: "primary",
    points: ["9 field types", "Mandatory or optional", "Dropdown, radio and checkbox options", "Length and number limits"],
  },
  {
    title: "Tickets and capacity",
    colour: "tertiary",
    points: ["Several categories per event", "Seat limits per category and event", "Opening and closing dates", "Live seats left, no overbooking"],
  },
  {
    title: "Participants",
    colour: "primary",
    points: ["Search by name, email or phone", "Filter by ticket and date", "Every submitted answer", "Export to CSV"],
  },
  {
    title: "Dashboard",
    colour: "secondary",
    points: ["Registrations over time", "Share of each ticket category", "Seats filled", "Upcoming, past and recent activity"],
  },
] as const;

const ALSO = [
  "Confirmation email",
  "Unique registration ID",
  "Downloadable QR code ticket",
  "Publish, unpublish, close or cancel",
  "One registration per email",
  "Private to your organization",
  "Works on phone, tablet and desktop",
];

const AUDIENCES = [
  ["Colleges", "Fests, hackathons, workshops", "secondary"],
  ["Companies", "Meetups, launches, trainings", "tertiary"],
  ["Communities", "Conferences, culture, sports", "primary"],
] as const;

const FAQS = [
  ["Does it cost anything for participants?", "No. All registrations are free and there is no payment step."],
  ["Do visitors need an account?", "No. They open your link, choose a ticket and fill the form."],
  ["What happens when seats run out?", "The page shows that the event is full and stops accepting registrations."],
  ["Can another organization see my participants?", "No. Access is checked on the server for every request."],
] as const;

const pill = "inline-block rounded-full px-7 py-3.5 font-extrabold transition hover:-translate-y-0.5 active:scale-95";
const lime = { background: "var(--event-primary)", color: "var(--event-on-primary)" };
const tone = (name: string) => ({ background: `var(--event-${name})`, color: `var(--event-on-${name})` });
const wrap = "mx-auto max-w-6xl px-5";
const heading = "mb-10 text-4xl leading-none font-extrabold tracking-tight sm:text-6xl";

export default function Home() {
  return (
    <div style={themeStyle(PRESETS[0].theme)} className="min-h-screen overflow-x-hidden">
      <nav className={`${wrap} flex items-center gap-2 py-5 font-bold sm:gap-6`}>
        <Link href="/" className="mr-auto text-xl font-black tracking-tight">{SITE_NAME}</Link>
        <a href="#features" className="hidden md:block">Features</a>
        <a href="#how" className="hidden md:block">How it works</a>
        <a href="#who" className="hidden md:block">Who it is for</a>
        <a href="#faq" className="hidden md:block">FAQ</a>
        <Link href="/login" className="px-2">Log in</Link>
        <Link href="/signup" className={`${pill} !px-5 !py-2.5`} style={lime}>Get started</Link>
      </nav>

      <main>
        <header className={`${wrap} relative isolate pt-10 pb-24`}>
          <div
            aria-hidden
            className="absolute top-4 -right-28 -z-10 size-80 rounded-full opacity-50 [mask:radial-gradient(circle,transparent_34%,#000_35%)] sm:size-[26rem] md:opacity-100"
            style={{ background: "conic-gradient(var(--event-secondary), var(--event-tertiary), var(--event-primary), var(--event-secondary))" }}
          />
          <h1 className="animate-rise text-6xl leading-[0.92] font-extrabold tracking-tighter uppercase sm:text-8xl lg:text-[8.5rem]">
            Fill every
            <br />
            seat. <span style={{ color: "var(--event-primary)" }}>Fast.</span>
          </h1>
          <p className="mt-7 max-w-md animate-rise text-lg opacity-85">
            Launch an event page on your own subdomain, collect free registrations and know exactly who is coming.
          </p>
          <div className="mt-8 flex flex-wrap gap-3">
            <Link href="/signup" className={pill} style={lime}>Create your organization</Link>
            <a href="#how" className={`${pill} border-2 border-current/30`}>See how</a>
          </div>
          <div aria-hidden className="mt-12 w-72 -rotate-6 animate-rise rounded-3xl p-7 shadow-2xl md:absolute md:right-10 md:bottom-8 md:mt-0" style={lime}>
            <p className="text-3xl leading-tight font-black">Your event<br />goes here</p>
            <p className="font-semibold">your-company.{PUBLIC_DOMAIN}</p>
            <p className="mt-4 border-t-2 border-dashed border-current/40 pt-3 text-sm font-extrabold">General · Free · Seats live</p>
          </div>
        </header>

        <div aria-hidden className="py-4">
          <div className="-mx-10 -rotate-3 py-3" style={lime}>
            <ScrollSlide speed={0.35} className="text-5xl font-black tracking-tight uppercase sm:text-7xl">
              {Array(4).fill("Register · Free · Publish · Share").join(" · ")}
            </ScrollSlide>
          </div>
          <div className="-mx-10 -mt-5 rotate-2 py-3" style={tone("tertiary")}>
            <ScrollSlide speed={-0.25} className="text-5xl font-black tracking-tight uppercase sm:text-7xl">
              {Array(4).fill("Pages · Forms · Tickets · Dashboard").join(" · ")}
            </ScrollSlide>
          </div>
        </div>

        <section id="what" className={`${wrap} pt-24`}>
          <Reveal>
            <p className="max-w-4xl text-3xl leading-tight font-extrabold text-balance sm:text-4xl">
              {SITE_NAME} is an event management and registration platform. You publish events; we handle the pages,
              forms, seat limits, confirmation emails and the participant list.
            </p>
          </Reveal>
        </section>

        <section id="features" className={`${wrap} scroll-mt-6 pt-24`}>
          <Reveal><h2 className={heading}>Everything your<br />event needs</h2></Reveal>
          <ul className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
            {FEATURES.map((feature, i) => (
              <li key={feature.title}>
                <Reveal delay={(i % 3) * 90} className="h-full">
                  <div className="h-full rounded-[30px] p-7 transition hover:-rotate-1" style={tone(feature.colour)}>
                    <h3 className="text-3xl leading-tight font-extrabold">{feature.title}</h3>
                    <ul className="mt-5 border-t-2 border-dashed border-current/40 pt-4 font-semibold">
                      {feature.points.map((point) => (
                        <li key={point} className="flex gap-2 py-1">
                          <span aria-hidden>✓</span>
                          {point}
                        </li>
                      ))}
                    </ul>
                  </div>
                </Reveal>
              </li>
            ))}
          </ul>
          <Reveal>
            <ul className="mt-6 flex flex-wrap gap-3">
              {ALSO.map((item) => (
                <li key={item} className="rounded-full border-2 border-current/25 px-5 py-2 font-bold">{item}</li>
              ))}
            </ul>
          </Reveal>
        </section>

        <section id="how" className={`${wrap} scroll-mt-6 py-24`}>
          <Reveal><h2 className={heading}>Four moves to a full house</h2></Reveal>
          <ol>
            {STEPS.map(([number, title, text]) => (
              <li key={number}>
                <Reveal>
                  <div className="grid gap-3 border-t-2 border-current/15 py-8 transition-[padding,background] hover:bg-(--event-secondary) hover:px-5 hover:text-(--event-on-secondary) md:grid-cols-[8rem_1fr_1.2fr] md:items-center">
                    <b className="text-5xl text-(--event-primary)">{number}</b>
                    <h3 className="text-3xl font-extrabold tracking-tight">{title}</h3>
                    <p className="opacity-85">{text}</p>
                  </div>
                </Reveal>
              </li>
            ))}
          </ol>
        </section>

        <section id="who" className={`${wrap} scroll-mt-6 pb-24`}>
          <Reveal><h2 className={heading}>Made for people<br />who gather people</h2></Reveal>
          <div className="grid gap-4 md:grid-cols-3">
            {AUDIENCES.map(([title, text, colour], i) => (
              <Reveal key={title} delay={i * 90}>
                <div className="flex min-h-64 flex-col justify-end rounded-[30px] p-8 transition hover:-rotate-2" style={tone(colour)}>
                  <h3 className="text-4xl font-extrabold">{title}</h3>
                  <p className="font-semibold">{text}</p>
                </div>
              </Reveal>
            ))}
          </div>
        </section>

        <section id="faq" className="mx-auto max-w-3xl scroll-mt-6 px-5 pb-24">
          <Reveal><h2 className={heading}>Good to know</h2></Reveal>
          <div className="space-y-3">
            {FAQS.map(([question, answer]) => (
              <details key={question} className="rounded-3xl border-2 border-current/15 px-6 py-4">
                <summary className="cursor-pointer text-lg font-bold">{question}</summary>
                <p className="mt-2 opacity-80">{answer}</p>
              </details>
            ))}
          </div>
        </section>

        <section className={`${wrap} pb-24`}>
          <Reveal>
            <div className="rounded-[44px] px-6 py-20 text-center" style={tone("secondary")}>
              <h2 className={heading}>Your stage is ready.</h2>
              <Link href="/signup" className={pill} style={lime}>Start free</Link>
            </div>
          </Reveal>
        </section>
      </main>

      <footer className="border-t-2 border-current/15 px-5 py-8 text-center text-sm">
        <b>{SITE_NAME}</b> · Event management and registration
      </footer>
    </div>
  );
}
