import type { NextConfig } from "next";

const backend = process.env.BACKEND_URL ?? "http://backend:8000";

const config: NextConfig = {
  output: "standalone",
  // Let the dev server accept organization subdomains.
  allowedDevOrigins: ["*.localhost"],
  // Django URLs end with "/"; do not let Next.js strip it.
  skipTrailingSlashRedirect: true,
  // The browser only ever talks to this origin, so cookies work without CORS.
  async rewrites() {
    return [
      { source: "/api/:path*", destination: `${backend}/api/:path*/` },
      { source: "/media/:path*", destination: `${backend}/media/:path*` },
    ];
  },
  async headers() {
    return [
      {
        source: "/:path*",
        headers: [
          { key: "X-Content-Type-Options", value: "nosniff" },
          { key: "X-Frame-Options", value: "DENY" },
          { key: "Referrer-Policy", value: "strict-origin-when-cross-origin" },
        ],
      },
    ];
  },
};

export default config;
