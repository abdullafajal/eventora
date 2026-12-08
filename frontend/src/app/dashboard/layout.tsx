"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect } from "react";
import { Button, Loading } from "@/components/ui";
import { api } from "@/lib/api";
import { SITE_NAME } from "@/lib/site";
import { ROOT_DOMAIN, siteUrl } from "@/lib/tenant";
import type { Organization } from "@/lib/types";
import { useApi } from "@/lib/use-api";

const LINKS = [
  { href: "/dashboard", label: "Overview" },
  { href: "/dashboard/events", label: "Events" },
  { href: "/dashboard/site", label: "Site builder" },
];

export default function DashboardLayout({ children }: { children: React.ReactNode }) {
  const router = useRouter();
  const pathname = usePathname();
  const { data, error } = useApi<Organization>("/auth/me/");

  // The server protects the data; this redirect is only for a friendly experience.
  useEffect(() => {
    if (error) router.replace("/login");
  }, [error, router]);

  if (!data) return <Loading label="Opening your dashboard" />;

  async function logout() {
    await api.post("/auth/logout/");
    router.replace("/login");
  }

  // "Events" stays highlighted on every event screen.
  const isActive = (href: string) => (href === "/dashboard" ? pathname === href : pathname.startsWith(href));
  const wide = /(site|page-builder)$/.test(pathname);

  return (
    <div className="min-h-screen md:grid md:grid-cols-[14.5rem_minmax(0,1fr)]">
      {/* A sidebar on larger screens, a top bar on phones. */}
      <aside className="flex flex-wrap items-center gap-1.5 border-b-2 border-line px-4 py-3 md:sticky md:top-0 md:h-screen md:flex-col md:flex-nowrap md:items-stretch md:overflow-y-auto md:border-r-2 md:border-b-0 md:py-6">
        <Link href="/dashboard" className="mr-3 text-2xl font-black tracking-tight md:mb-5 md:px-3">{SITE_NAME}</Link>
        <nav aria-label="Dashboard" className="order-last flex w-full gap-1 overflow-x-auto md:order-none md:w-auto md:flex-col">
          {LINKS.map((link) => (
            <Link
              key={link.href}
              href={link.href}
              aria-current={isActive(link.href) ? "page" : undefined}
              className="rounded-full px-4 py-2 font-bold whitespace-nowrap text-muted hover:text-text aria-[current=page]:bg-secondary aria-[current=page]:text-white"
            >
              {link.label}
            </Link>
          ))}
        </nav>
        <a
          href={siteUrl(data.slug)}
          target="_blank"
          className="mt-auto hidden -rotate-2 rounded-3xl bg-primary p-4 text-background transition hover:rotate-0 md:block"
        >
          <span className="block text-lg leading-tight font-extrabold">Visit your public site</span>
          <span className="block text-xs font-bold break-all">{data.slug}</span>
          <span className="block text-xs font-bold">.{ROOT_DOMAIN}</span>
        </a>
        <div className="ml-auto flex items-center gap-2 md:mt-3 md:ml-0 md:flex-col md:items-stretch">
          <span className="hidden truncate px-3 text-sm text-muted md:block">{data.name}</span>
          <Button variant="ghost" small onClick={logout}>Log out</Button>
        </div>
      </aside>
      <main className={`min-w-0 space-y-6 px-4 py-6 md:px-8 ${wide ? "" : "mx-auto w-full max-w-7xl"}`}>{children}</main>
    </div>
  );
}
