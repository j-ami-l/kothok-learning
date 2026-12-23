import type { NextConfig } from "next";

const config: NextConfig = {
  output: "export", // only files: no server, no login, runs on any web host
  trailingSlash: true,
  basePath: process.env.SITE_BASE_PATH || undefined, // e.g. "/kothok" on GitHub Pages
  poweredByHeader: false,
  env: { NEXT_PUBLIC_BASE_PATH: process.env.SITE_BASE_PATH ?? "" },
  devIndicators: false,
  experimental: { globalNotFound: true },
};
export default config;
