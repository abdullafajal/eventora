export type Organization = {
  id: number;
  name: string;
  slug: string;
  email: string;
  phone: string;
  description: string;
  logo: string | null;
};

export type EventStatus = "draft" | "published" | "cancelled";

export type EventItem = {
  id: number;
  slug: string;
  status: EventStatus;
  registrations_closed: boolean;
  name: string;
  description: string;
  category: string;
  date: string;
  start_time: string;
  end_time: string;
  mode: "online" | "offline";
  venue: string;
  online_url: string;
  organizer_name: string;
  contact_email: string;
  contact_phone: string;
  banner: string | null;
  logo: string | null;
  capacity: number | null;
  registration_start: string | null;
  registration_end: string | null;
  registration_count: number;
};

export type Ticket = {
  id: number;
  name: string;
  description: string;
  quantity: number;
  sold: number;
  remaining: number;
};

export type FieldType =
  | "short_text"
  | "long_text"
  | "email"
  | "phone"
  | "number"
  | "dropdown"
  | "radio"
  | "checkbox"
  | "date";

export type FormField = {
  id: number;
  key: string;
  label: string;
  field_type: FieldType;
  required: boolean;
  options: string[];
  rules: { min_length?: number; max_length?: number; min?: number; max?: number };
  role: "" | "name" | "email" | "phone";
  is_locked: boolean;
};

export type SectionType =
  | "about"
  | "schedule"
  | "speakers"
  | "sponsors"
  | "venue"
  | "faq"
  | "contact"
  | "hero"
  | "events"
  | "cards"
  | "band"
  | "gallery"
  | "video"
  | "cta";

export type BlockStyle = {
  tone?: "plain" | "primary" | "secondary" | "tertiary";
  align?: "left" | "center";
  width?: "narrow" | "normal" | "wide";
};

export type SectionItem = Record<string, string>;

export type SectionContent = Record<string, string | SectionItem[] | undefined> & {
  items?: SectionItem[];
};

export type Section = {
  id: number;
  section_type: SectionType;
  title: string;
  content: SectionContent;
  style: BlockStyle;
};

export type Theme = {
  primary_color: string;
  background_color: string;
  text_color: string;
  secondary_color?: string;
  tertiary_color?: string;
  font: "sans" | "serif" | "mono" | "display";
};

export type LandingPage = {
  template: "classic" | "spotlight";
  headline: string;
  subheadline: string;
  highlights: string[];
  theme: Theme;
  sections: Section[];
};

export type RegistrationState =
  | "open"
  | "not_published"
  | "cancelled"
  | "closed"
  | "not_started"
  | "ended"
  | "no_tickets"
  | "full";

export type PublicEvent = {
  slug: string;
  name: string;
  description: string;
  category: string;
  date: string;
  start_time: string;
  end_time: string;
  mode: "online" | "offline";
  venue: string;
  organizer_name: string;
  contact_email: string;
  contact_phone: string;
  banner: string | null;
  logo: string | null;
  organization: string;
  organization_slug: string;
  registration_state: RegistrationState;
  seats_remaining: number;
  tickets: { id: number; name: string; description: string; remaining: number }[];
  page: LandingPage;
  fields: FormField[];
};

export type Confirmation = {
  code: string;
  full_name: string;
  ticket_name: string;
  event_name: string;
  event_slug: string;
  date: string;
  start_time: string;
  venue: string;
  mode: "online" | "offline";
};

export type Paginated<T> = { count: number; next: string | null; previous: string | null; results: T[] };

export type Participant = {
  id: number;
  code: string;
  full_name: string;
  email: string;
  phone: string;
  ticket_name: string;
  created_at: string;
};

export type ParticipantDetail = Participant & {
  answers: { key: string; label: string; value: string | number | string[] | null }[];
};

export type Dashboard = {
  total_events: number;
  active_events: number;
  total_registrations: number;
  upcoming_events: EventItem[];
  past_events: EventItem[];
  recent_registrations: {
    code: string;
    full_name: string;
    event_id: number;
    event_name: string;
    ticket_name: string;
    created_at: string;
  }[];
};

export type Stats = {
  total_registrations: number;
  seats_remaining: number;
  registration_state: RegistrationState;
  tickets: { id: number; name: string; quantity: number; sold: number; remaining: number }[];
  over_time: { day: string; count: number }[];
};

export type EventCard = {
  slug: string;
  name: string;
  summary: string;
  category: string;
  date: string;
  start_time: string;
  mode: "online" | "offline";
  venue: string;
  banner: string | null;
  registration_state: RegistrationState;
  seats_remaining: number;
};

export type SiteDocument = { theme: Theme; sections: Section[] };

export type OrganizationSite = SiteDocument & {
  name: string;
  slug: string;
  description: string;
  logo: string | null;
  upcoming: EventCard[];
  past: EventCard[];
};

export type Analytics = {
  days: number;
  total: number;
  previous_total: number;
  daily: { day: string; count: number }[];
  ticket_mix: { name: string; count: number; other: boolean }[];
  by_event: { event_id: number; name: string; count: number }[];
  seats: { taken: number; total: number };
};
