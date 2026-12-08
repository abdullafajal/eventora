/** Server-side reads for public pages. The browser never imports this file. */
import { notFound } from "next/navigation";

const BACKEND = process.env.BACKEND_URL ?? "http://backend:8000";

export async function serverGet<T>(path: string): Promise<T> {
  // Django caches these responses and knows when to invalidate, so Next.js must not.
  const response = await fetch(`${BACKEND}/api/v1${path}`, { cache: "no-store" });
  if (response.status === 404) notFound();
  if (!response.ok) throw new Error(`Backend responded ${response.status}`);
  return (await response.json()) as T;
}
