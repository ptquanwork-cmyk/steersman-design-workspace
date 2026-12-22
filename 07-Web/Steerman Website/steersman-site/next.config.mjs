/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  poweredByHeader: false,
  images: {
    // Packshot PNGs keep transparency; serve modern formats where possible.
    formats: ["image/avif", "image/webp"],
  },
  async redirects() {
    // Root "/" -> default locale. Middleware also handles locale negotiation,
    // this is a safety net for static contexts.
    return [
      { source: "/", destination: "/en", permanent: false },
    ];
  },
};

export default nextConfig;
