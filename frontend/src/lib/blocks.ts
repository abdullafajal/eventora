/** The built-in blocks of the drag-and-drop builder. Shapes match the backend serializers. */
import type { SectionContent, SectionType } from "@/lib/types";

export type InputSpec = { key: string; label: string; kind?: "long" | "image" };

export type BlockSpec = {
  label: string;
  icon: string;
  description: string;
  fields: InputSpec[];
  /** Inputs of one repeated item, for list blocks. */
  item?: InputSpec[];
  starter: () => SectionContent;
};

const link: InputSpec = { key: "button_url", label: "Button link (https://…, /event/…, #section)" };

export const BLOCKS: Record<SectionType, BlockSpec> = {
  hero: {
    label: "Hero banner", icon: "★", description: "Big headline with a button",
    fields: [{ key: "kicker", label: "Small line" }, { key: "heading", label: "Headline" }, { key: "text", label: "Text", kind: "long" }, { key: "button_label", label: "Button text" }, link, { key: "image", label: "Image", kind: "image" }],
    starter: () => ({ kicker: "Welcome", heading: "Your big headline", text: "Say what makes this worth showing up for.", button_label: "See more", button_url: "#events" }),
  },
  events: {
    label: "Our events", icon: "▦", description: "Your published events",
    fields: [{ key: "empty_text", label: "Message when there are no events" }],
    starter: () => ({ empty_text: "No upcoming events right now." }),
  },
  about: {
    label: "Text and image", icon: "¶", description: "A paragraph with a picture",
    fields: [{ key: "body", label: "Text", kind: "long" }, { key: "image", label: "Image", kind: "image" }],
    starter: () => ({ body: "Tell your story here." }),
  },
  cards: {
    label: "Cards", icon: "▤", description: "Colourful highlight cards",
    fields: [], item: [{ key: "title", label: "Title" }, { key: "text", label: "Text", kind: "long" }],
    starter: () => ({ items: [{ title: "Learn", text: "Talks and workshops" }, { title: "Meet", text: "People like you" }, { title: "Build", text: "Something new" }] }),
  },
  band: {
    label: "Moving strip", icon: "≋", description: "Bold words that slide on scroll",
    fields: [{ key: "words", label: "Words (separate with ·)" }],
    starter: () => ({ words: "Register · Free · Join us" }),
  },
  cta: {
    label: "Call to action", icon: "➜", description: "Text with a large button",
    fields: [{ key: "text", label: "Text", kind: "long" }, { key: "button_label", label: "Button text" }, link],
    starter: () => ({ text: "Seats are limited.", button_label: "Register", button_url: "#register" }),
  },
  schedule: {
    label: "Schedule", icon: "◷", description: "Timeline of the day",
    fields: [], item: [{ key: "time", label: "Time" }, { key: "title", label: "Title" }, { key: "description", label: "Description", kind: "long" }],
    starter: () => ({ items: [{ time: "10:00", title: "Opening", description: "" }] }),
  },
  speakers: {
    label: "Speakers / people", icon: "☺", description: "Photos and bios",
    fields: [], item: [{ key: "name", label: "Name" }, { key: "role", label: "Role" }, { key: "bio", label: "Short bio", kind: "long" }, { key: "image", label: "Photo", kind: "image" }],
    starter: () => ({ items: [{ name: "Speaker name", role: "Role" }] }),
  },
  sponsors: {
    label: "Sponsors", icon: "◆", description: "Logos and links",
    fields: [], item: [{ key: "name", label: "Name" }, { key: "url", label: "Website (https://…)" }, { key: "image", label: "Logo", kind: "image" }],
    starter: () => ({ items: [{ name: "Sponsor name" }] }),
  },
  gallery: {
    label: "Gallery", icon: "▣", description: "A grid of photos",
    fields: [], item: [{ key: "image", label: "Image", kind: "image" }, { key: "caption", label: "Caption" }],
    starter: () => ({ items: [] }),
  },
  video: {
    label: "Video", icon: "▶", description: "YouTube or Vimeo",
    fields: [{ key: "url", label: "Video link" }],
    starter: () => ({ url: "" }),
  },
  venue: {
    label: "Venue / location", icon: "⌖", description: "Address and map link",
    fields: [{ key: "address", label: "Address", kind: "long" }, { key: "map_url", label: "Map link (https://…)" }, { key: "notes", label: "Directions or notes", kind: "long" }],
    starter: () => ({ address: "Your venue address" }),
  },
  faq: {
    label: "FAQs", icon: "?", description: "Questions and answers",
    fields: [], item: [{ key: "question", label: "Question" }, { key: "answer", label: "Answer", kind: "long" }],
    starter: () => ({ items: [{ question: "Is it free?", answer: "Yes, registration is free." }] }),
  },
  contact: {
    label: "Contact", icon: "✉", description: "Email, phone, website",
    fields: [{ key: "email", label: "Email" }, { key: "phone", label: "Phone" }, { key: "website", label: "Website (https://…)" }],
    starter: () => ({ email: "", phone: "" }),
  },
};

export const EVENT_BLOCKS: SectionType[] = ["about", "schedule", "speakers", "sponsors", "venue", "faq", "contact", "cards", "band", "gallery", "video", "cta"];
export const SITE_BLOCKS: SectionType[] = ["hero", "events", "about", "cards", "band", "cta", "speakers", "sponsors", "gallery", "video", "venue", "faq", "contact"];
