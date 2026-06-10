import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  reactStrictMode: true,
  transpilePackages: ["leaflet", "react-leaflet"],
  images: {
    domains: ["openstreetmap.org", "tile.openstreetmap.org"],
  },
};

export default nextConfig;
