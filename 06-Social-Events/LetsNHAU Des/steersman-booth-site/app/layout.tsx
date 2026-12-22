import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Steersman × Let's Nhậu — Booth Experience",
  description: "Interactive 3D booth concept, artwork system and visitor flow for Steersman Brewery.",
  icons: { icon: "/brand/logo-horizon.webp" },
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="vi">
      <body>{children}</body>
    </html>
  );
}
