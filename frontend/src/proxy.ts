import { NextResponse, type NextRequest } from "next/server";
import { rootUrl, subdomainOf } from "@/lib/tenant";

/** Serve an organization's site on its subdomain. */
export function proxy(request: NextRequest) {
  const slug = subdomainOf(request.headers.get("host") ?? "");
  if (!slug) return NextResponse.next();

  const { pathname, search } = request.nextUrl;
  if (pathname === "/") {
    return NextResponse.rewrite(new URL(`/org/${slug}${search}`, request.url));
  }
  // Login cookies belong to the root domain, so account pages live only there.
  if (/^\/(login|signup|dashboard)(\/|$)/.test(pathname)) {
    return NextResponse.redirect(rootUrl(`${pathname}${search}`));
  }
  return NextResponse.next();
}

export const config = { matcher: ["/((?!api|media|_next|favicon.ico).*)"] };
