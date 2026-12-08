"use client";

import Link from "next/link";
import { useParams, usePathname } from "next/navigation";

const TABS = [
  ["", "Overview"],
  ["/edit", "1. Details"],
  ["/page-builder", "2. Landing page"],
  ["/form", "3. Form"],
  ["/tickets", "4. Tickets"],
  ["/preview", "5. Preview"],
  ["/participants", "Participants"],
] as const;

export default function EventLayout({ children }: { children: React.ReactNode }) {
  const { id } = useParams<{ id: string }>();
  const pathname = usePathname();
  return (
    <>
      <nav aria-label="Event steps" className="flex gap-1 overflow-x-auto border-b border-line pb-2">
        {TABS.map(([suffix, label]) => {
          const href = `/dashboard/events/${id}${suffix}`;
          return (
            <Link
              key={label}
              href={href}
              aria-current={pathname === href ? "page" : undefined}
              className="rounded-full px-4 py-1.5 text-sm font-bold whitespace-nowrap text-muted hover:bg-surface aria-[current=page]:bg-primary aria-[current=page]:text-background"
            >
              {label}
            </Link>
          );
        })}
      </nav>
      {children}
    </>
  );
}
