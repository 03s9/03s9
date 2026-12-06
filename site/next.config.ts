import type { NextConfig } from "next";

// Project Pages live under /03s9; plain <img> tags need this prefix too.
const basePath = "/03s9";

const nextConfig: NextConfig = {
  output: "export",
  basePath,
  images: { unoptimized: true },
  transpilePackages: ["three"],
  env: { NEXT_PUBLIC_BASE_PATH: basePath },
};

export default nextConfig;
