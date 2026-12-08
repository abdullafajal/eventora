/** The only place in the browser that talks to the backend. */
import { logger } from "@/lib/logger";

const BASE = "/api/v1";

export type FieldErrors = Record<string, unknown>;

export class ApiError extends Error {
  constructor(
    message: string,
    public status: number,
    public errors: FieldErrors = {},
  ) {
    super(message);
  }
}

function csrfToken(): string {
  return document.cookie.match(/(?:^|; )csrftoken=([^;]+)/)?.[1] ?? "";
}

async function ensureCsrf(): Promise<void> {
  if (!csrfToken()) await fetch(`${BASE}/auth/csrf/`, { credentials: "same-origin" });
}

async function send(path: string, method: string, body?: unknown): Promise<Response> {
  const headers: Record<string, string> = {};
  if (method !== "GET") {
    await ensureCsrf();
    headers["X-CSRFToken"] = csrfToken();
  }
  let payload: BodyInit | undefined;
  if (body instanceof FormData) payload = body;
  else if (body !== undefined) {
    headers["Content-Type"] = "application/json";
    payload = JSON.stringify(body);
  }
  return fetch(`${BASE}${path}`, { method, headers, body: payload, credentials: "same-origin" });
}

let refreshing: Promise<boolean> | null = null;

/** Many requests can expire together; they share one refresh call. */
function refreshSession(): Promise<boolean> {
  refreshing ??= send("/auth/refresh/", "POST")
    .then((response) => response.ok)
    .finally(() => (refreshing = null));
  return refreshing;
}

async function request(path: string, method = "GET", body?: unknown): Promise<Response> {
  let response: Response;
  try {
    response = await send(path, method, body);
    const isAuthCall = path.startsWith("/auth/") && path !== "/auth/me/";
    if (response.status === 401 && !isAuthCall && (await refreshSession())) {
      response = await send(path, method, body);
    }
  } catch (error) {
    logger.warn("Network request failed", { path: path.split("?")[0], reason: String(error) });
    throw new ApiError("Cannot reach the server. Check your connection and try again.", 0);
  }
  if (!response.ok) {
    const data = await response.json().catch(() => ({}));
    const message =
      response.status === 429
        ? "Too many attempts. Please wait a minute and try again."
        : (data.detail ?? "Something went wrong. Please try again.");
    if (response.status >= 500) {
      logger.error("Server error", new Error(`HTTP ${response.status}`), {
        path: path.split("?")[0],
      });
    }
    throw new ApiError(message, response.status, data.errors ?? {});
  }
  return response;
}

async function json<T>(path: string, method = "GET", body?: unknown): Promise<T> {
  const response = await request(path, method, body);
  return (response.status === 204 ? undefined : await response.json()) as T;
}

export const api = {
  get: <T>(path: string) => json<T>(path),
  post: <T = void>(path: string, body: unknown = {}) => json<T>(path, "POST", body),
  put: <T>(path: string, body: unknown) => json<T>(path, "PUT", body),
  patch: <T = void>(path: string, body: unknown) => json<T>(path, "PATCH", body),
  delete: (path: string) => json<void>(path, "DELETE"),
  async download(path: string, filename: string): Promise<void> {
    const blob = await (await request(path)).blob();
    const url = URL.createObjectURL(blob);
    const link = Object.assign(document.createElement("a"), { href: url, download: filename });
    link.click();
    URL.revokeObjectURL(url);
  },
};

/** Names people see, for messages that would otherwise say "this field". */
const NAMES: Record<string, string> = {
  label: "Label",
  options: "Options",
  name: "Name",
  title: "Title",
  question: "Question",
  answer: "Answer",
  url: "Website link",
  map_url: "Map link",
  website: "Website",
  email: "Email",
  phone: "Phone",
  quantity: "Number of seats",
  headline: "Headline",
  highlights: "Highlights",
};

/** First error message for a field, in plain words: backend keys are never shown. */
export function errorText(value: unknown, key = ""): string | undefined {
  if (!value) return undefined;
  if (typeof value === "string") {
    const name = NAMES[key];
    return name ? value.replace(/^This field/, name).replace(/this field/, name) : value;
  }
  if (Array.isArray(value)) {
    for (const [index, entry] of value.entries()) {
      const text = errorText(entry, key);
      // A list of objects is a list of items in a page section.
      if (text) return typeof entry === "object" ? `Item ${index + 1}: ${text}` : text;
    }
    return undefined;
  }
  for (const [childKey, child] of Object.entries(value as FieldErrors)) {
    const text = errorText(child, Number.isNaN(Number(childKey)) ? childKey : key);
    if (text) return text;
  }
  return undefined;
}

export function messageOf(error: unknown): string {
  if (error instanceof ApiError) {
    return errorText(error.errors.non_field_errors) ?? errorText(error.errors) ?? error.message;
  }
  return "Something went wrong. Please try again.";
}
