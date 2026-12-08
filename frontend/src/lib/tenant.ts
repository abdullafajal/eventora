/** Organization subdomains: <slug>.<root domain>. */
export const ROOT_DOMAIN = process.env.NEXT_PUBLIC_ROOT_DOMAIN ?? "localhost:3000";

const rootHost = ROOT_DOMAIN.split(":")[0];

/** "acme.localhost:3000" -> "acme"; the root domain and "www" give null. */
export function subdomainOf(host: string): string | null {
  const name = host.split(":")[0].toLowerCase();
  if (!name.endsWith(`.${rootHost}`)) return null;
  const label = name.slice(0, -(rootHost.length + 1));
  return /^[a-z0-9-]+$/.test(label) && label !== "www" ? label : null;
}

const protocol = rootHost === "localhost" ? "http" : "https";

export const siteUrl = (slug: string) => `${protocol}://${slug}.${ROOT_DOMAIN}`;
export const rootUrl = (path = "/") => `${protocol}://${ROOT_DOMAIN}${path}`;
