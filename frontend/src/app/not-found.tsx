import Link from "next/link";
import { buttonClass } from "@/components/button-class";
import { Ring } from "@/components/ring";

export default function NotFound() {
  return (
    <main className="relative isolate flex min-h-screen flex-col items-center justify-center gap-5 overflow-hidden px-4 text-center">
      <Ring className="-z-10 size-[30rem] opacity-30" />
      <p className="text-8xl font-extrabold text-primary sm:text-9xl">404</p>
      <h1 className="text-3xl font-extrabold uppercase">Page not found</h1>
      <p className="text-muted">This link is wrong, or the event is not published.</p>
      <Link href="/" className={buttonClass()}>Go home</Link>
    </main>
  );
}
