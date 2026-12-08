/** The product's public name. Set NEXT_PUBLIC_SITE_NAME in .env. */
export const SITE_NAME = process.env.NEXT_PUBLIC_SITE_NAME ?? "Eventora";

/**
 * Domain written in marketing text. Real links use ROOT_DOMAIN (lib/tenant.ts), which is
 * localhost during development.
 */
export const PUBLIC_DOMAIN = process.env.NEXT_PUBLIC_PUBLIC_DOMAIN ?? "eventora.com";
