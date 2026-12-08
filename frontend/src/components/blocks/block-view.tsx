/* eslint-disable @next/next/no-img-element -- uploads are served by the API, any size. */
/** One block, drawn the same way in the builder canvas and on the public pages. */
import { EventCards } from "@/components/blocks/event-cards";
import { ScrollSlide } from "@/components/scroll-slide";
import type { EventCard, Section, SectionItem } from "@/lib/types";

type Data = { upcoming: EventCard[]; past: EventCard[] };

const WIDTHS = { narrow: "max-w-2xl", normal: "max-w-5xl", wide: "max-w-7xl" };
const CARD_TONES = ["secondary", "tertiary", "primary"] as const;

const button = "inline-block rounded-full px-7 py-3.5 font-extrabold transition hover:-translate-y-0.5 active:scale-95";
const external = { target: "_blank", rel: "noopener noreferrer nofollow" } as const;

/** Only YouTube and Vimeo are embedded, using just the id taken from the link. */
function embedUrl(url: string): string | null {
  const youtube = url.match(/(?:youtu\.be\/|youtube\.com\/(?:watch\?v=|embed\/|shorts\/))([\w-]{11})/);
  if (youtube) return `https://www.youtube-nocookie.com/embed/${youtube[1]}`;
  const vimeo = url.match(/vimeo\.com\/(\d{6,12})/);
  return vimeo ? `https://player.vimeo.com/video/${vimeo[1]}` : null;
}

function Body({ section, data, onTone }: { section: Section; data?: Data; onTone: boolean }) {
  const items: SectionItem[] = section.content.items ?? [];
  const content = section.content as Record<string, string>;
  const accent = onTone ? "currentColor" : "var(--event-primary)";
  const cta = onTone
    ? { background: "var(--event-bg)", color: "var(--event-ink)" }
    : { background: "var(--event-primary)", color: "var(--event-on-primary)" };

  switch (section.section_type) {
    case "hero":
      return (
        <div className="grid items-center gap-10 py-8 @3xl:grid-cols-[1.3fr_1fr]">
          <div className={content.image ? "" : "@3xl:col-span-2"}>
            <p className="font-extrabold tracking-widest uppercase" style={{ color: accent }}>{content.kicker}</p>
            <h1 className="mt-3 text-5xl leading-[0.95] font-extrabold tracking-tight text-balance uppercase @2xl:text-7xl @5xl:text-8xl">{content.heading}</h1>
            <p className="mt-6 text-lg whitespace-pre-line opacity-90">{content.text}</p>
            {content.button_label && content.button_url && (
              <a href={content.button_url} className={`${button} mt-8`} style={cta}>{content.button_label}</a>
            )}
          </div>
          {content.image && <img src={content.image} alt="" className="w-full rotate-2 rounded-[30px] object-cover" />}
        </div>
      );
    case "band":
      return (
        <ScrollSlide className="text-5xl font-black tracking-tight uppercase @2xl:text-7xl">
          {Array(8).fill(content.words).join(" · ")}
        </ScrollSlide>
      );
    case "events":
      if (!data?.upcoming.length && !data?.past.length) return <p className="py-8 opacity-80">{content.empty_text}</p>;
      return (
        <div className="space-y-10">
          {data.upcoming.length > 0 ? <EventCards events={data.upcoming} /> : <p className="opacity-80">{content.empty_text}</p>}
          {data.past.length > 0 && (
            <div>
              <h3 className="mb-4 text-xl font-extrabold">Past events</h3>
              <EventCards events={data.past} past />
            </div>
          )}
        </div>
      );
    case "about":
      return (
        <>
          {content.image && <img src={content.image} alt="" className="mb-6 w-full rounded-[30px]" />}
          <p className="text-lg whitespace-pre-line">{content.body}</p>
        </>
      );
    case "cards":
      return (
        <ul className="grid gap-4 text-left @xl:grid-cols-3">
          {items.map((item, i) => {
            const tone = CARD_TONES[i % CARD_TONES.length];
            return (
              <li key={i} className="flex min-h-48 flex-col justify-end rounded-[30px] p-7 transition hover:-rotate-2" style={{ background: `var(--event-${tone})`, color: `var(--event-on-${tone})` }}>
                <h3 className="text-3xl font-extrabold">{item.title}</h3>
                <p className="mt-1 font-medium">{item.text}</p>
              </li>
            );
          })}
        </ul>
      );
    case "cta":
      return (
        <div className="py-6">
          <p className="text-3xl font-extrabold text-balance whitespace-pre-line @2xl:text-5xl">{content.text}</p>
          {content.button_label && content.button_url && (
            <a href={content.button_url} className={`${button} mt-8`} style={cta}>{content.button_label}</a>
          )}
        </div>
      );
    case "schedule":
      return (
        <ol className="text-left">
          {items.map((item, i) => (
            <li key={i} className="grid gap-2 border-t-2 border-current/15 py-5 @xl:grid-cols-[9rem_1fr]">
              <span className="text-2xl font-extrabold" style={{ color: accent }}>{item.time}</span>
              <span>
                <span className="block text-xl font-bold">{item.title}</span>
                <span className="opacity-80">{item.description}</span>
              </span>
            </li>
          ))}
        </ol>
      );
    case "speakers":
    case "sponsors":
      return (
        <ul className="grid gap-4 text-center @md:grid-cols-2 @3xl:grid-cols-3">
          {items.map((item, i) => (
            <li key={i} className="rounded-[30px] border-2 border-current/15 p-6">
              {item.image && <img src={item.image} alt={item.name} className="mx-auto mb-4 size-28 rounded-full object-cover" />}
              {item.url ? (
                <a href={item.url} {...external} className="text-lg font-extrabold underline">{item.name}</a>
              ) : (
                <p className="text-lg font-extrabold">{item.name}</p>
              )}
              <p className="text-sm font-semibold">{item.role}</p>
              <p className="mt-2 text-sm opacity-80">{item.bio}</p>
            </li>
          ))}
        </ul>
      );
    case "gallery":
      return (
        <ul className="grid grid-cols-2 gap-3 @3xl:grid-cols-3">
          {items.filter((item) => item.image).map((item, i) => (
            <li key={i}>
              <img src={item.image} alt={item.caption ?? ""} className="aspect-square w-full rounded-3xl object-cover" />
              {item.caption && <p className="mt-1 text-sm opacity-80">{item.caption}</p>}
            </li>
          ))}
        </ul>
      );
    case "video": {
      const src = embedUrl(content.url ?? "");
      if (src) return <iframe src={src} title={section.title || "Video"} allowFullScreen className="aspect-video w-full rounded-[30px]" />;
      return content.url ? (
        <a href={content.url} {...external} className="underline">Watch the video</a>
      ) : (
        <p className="opacity-70">Add a YouTube or Vimeo link.</p>
      );
    }
    case "faq":
      return (
        <div className="space-y-3 text-left">
          {items.map((item, i) => (
            <details key={i} className="rounded-3xl border-2 border-current/15 px-6 py-4">
              <summary className="cursor-pointer text-lg font-bold">{item.question}</summary>
              <p className="mt-2 whitespace-pre-line opacity-80">{item.answer}</p>
            </details>
          ))}
        </div>
      );
    case "venue":
      return (
        <div className="space-y-2">
          <p className="text-2xl font-bold whitespace-pre-line">{content.address}</p>
          <p className="opacity-80">{content.notes}</p>
          {content.map_url && <a href={content.map_url} {...external} className="underline">Open map</a>}
        </div>
      );
    case "contact":
      return (
        <ul className="space-y-1 text-lg">
          {content.email && <li>Email: <a href={`mailto:${content.email}`} className="underline">{content.email}</a></li>}
          {content.phone && <li>Phone: <a href={`tel:${content.phone}`} className="underline">{content.phone}</a></li>}
          {content.website && <li><a href={content.website} {...external} className="underline">{content.website}</a></li>}
        </ul>
      );
  }
}

export function BlockView({ section, data }: { section: Section; data?: Data }) {
  const { tone = "plain", align = "left", width = "normal" } = section.style ?? {};
  const onTone = tone !== "plain";
  const paint = onTone ? { background: `var(--event-${tone})`, color: `var(--event-on-${tone})` } : undefined;

  if (section.section_type === "band") {
    return (
      <section className="@container overflow-hidden py-6">
        <div className="-rotate-2 py-3" style={paint}>
          <Body section={section} onTone={onTone} />
        </div>
      </section>
    );
  }
  return (
    // Container queries, so blocks adapt to the builder canvas as well as to real screens.
    <section id={section.section_type} className="@container scroll-mt-6 px-5 py-12" style={paint}>
      <div className={`mx-auto ${WIDTHS[width]} ${align === "center" ? "text-center" : ""}`}>
        {section.title && section.section_type !== "hero" && (
          <h2 className="mb-6 text-4xl font-extrabold tracking-tight @2xl:text-5xl">{section.title}</h2>
        )}
        <Body section={section} data={data} onTone={onTone} />
      </div>
    </section>
  );
}
