import Link from "next/link";
import { Ring } from "@/components/ring";
import { SITE_NAME } from "@/lib/site";

export default function AuthLayout({ children }: { children: React.ReactNode }) {
  return (
    <div className="relative isolate min-h-screen overflow-hidden">
      <Ring className="-top-32 -right-32 -z-10 size-96 opacity-60" />
      <header className="mx-auto max-w-6xl px-5 py-5">
        <Link href="/" className="text-xl font-black tracking-tight">{SITE_NAME}</Link>
      </header>
      <main className="mx-auto grid max-w-6xl items-start gap-10 px-5 py-6 lg:grid-cols-[1.1fr_1fr] lg:py-12">
        <div className="lg:sticky lg:top-12">
          <p className="animate-rise text-5xl leading-[0.92] font-extrabold tracking-tighter uppercase sm:text-7xl lg:text-8xl">
            Fill every
            <br />
            seat. <span className="text-primary">Fast.</span>
          </p>
          <p className="mt-6 max-w-sm text-lg text-muted">
            Your own event site, registration forms and a participant dashboard.
          </p>
          <div aria-hidden className="mt-10 hidden w-64 -rotate-6 rounded-3xl bg-pink p-6 text-background shadow-2xl lg:block">
            <p className="text-3xl leading-tight font-black">Free registrations</p>
            <p className="mt-4 border-t-2 border-dashed border-current/40 pt-3 text-sm font-extrabold">Pages · Forms · Tickets</p>
          </div>
        </div>
        <div className="w-full max-w-md animate-rise justify-self-center lg:justify-self-end">{children}</div>
      </main>
    </div>
  );
}
