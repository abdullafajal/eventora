import * as Sentry from "@sentry/nextjs";

/** One place for frontend logging. Never pass form values or other personal data. */
export const logger = {
  warn(message: string, context: Record<string, string | number> = {}): void {
    console.warn(`[eventora] ${message}`, context);
  },
  error(message: string, error: unknown, context: Record<string, string | number> = {}): void {
    console.error(`[eventora] ${message}`, context, error);
    Sentry.captureException(error, { extra: { message, ...context } });
  },
};
