

import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  output: "export",
  basePath: "/bivariate_four_bins",
  trailingSlash: true,

  images: {
    unoptimized: true,
  },

  devIndicators: false,

  experimental: {
    agentFeedback: true,
  },

  turbopack: {
    rules: {
      "*.css": {
        loaders: ["@tailwindcss/turbopack"],
        as: "*.css",
      },
    },
  },
};

export default nextConfig;
