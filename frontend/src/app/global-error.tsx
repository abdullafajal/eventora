"use client";

import { useEffect } from "react";
import { logger } from "@/lib/logger";
import "./globals.css";

export default function GlobalError({ error, reset }: { error: Error; reset: () => void }) {
  useEffect(() => logger.error("Unhandled UI error", error), [error]);
  return (
    <html lang="en">
      <body className="flex min-h-screen flex-col items-center justify-center gap-4">
        <h1 className="text-3xl font-extrabold uppercase">Something went wrong</h1>
        <button onClick={reset} className="rounded-full bg-primary px-6 py-3 font-extrabold text-background">
          Try again
        </button>
      </body>
    </html>
  );
}
