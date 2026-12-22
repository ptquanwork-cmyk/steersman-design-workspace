import type { Metadata, Viewport } from "next";
import { notFound } from "next/navigation";
import "../globals.css";
import "../pirate.css";
import { bronco, geist } from "../fonts";
import { locales, isLocale, type Locale } from "@/i18n/config";
import { getDictionary } from "@/i18n/dictionaries";
import { SITE_URL, alternates } from "@/lib/seo";
import Header from "@/components/Header";
import Footer from "@/components/Footer";
import AgeGate from "@/components/AgeGate";
import CookieConsent from "@/components/CookieConsent";
import Analytics from "@/components/Analytics";

export function generateStaticParams() {
  return locales.map((locale) => ({ locale }));
}

export const viewport: Viewport = {
  themeColor: "#14110c",
  width: "device-width",
  initialScale: 1,
};

export async function generateMetadata({
  params,
}: {
  params: Promise<{ locale: string }>;
}): Promise<Metadata> {
  const { locale } = await params;
  const loc: Locale = isLocale(locale) ? locale : "en";
  const dict = getDictionary(loc);
  return {
    metadataBase: new URL(SITE_URL),
    title: {
      default: `${dict.brand.name} — ${dict.brand.tagline}`,
      template: `%s · ${dict.brand.name}`,
    },
    description: dict.brand.tagline,
    applicationName: dict.brand.name,
    alternates: { canonical: `${SITE_URL}/${loc}`, ...alternates("/") },
    icons: { icon: "/logo-steersman.png", apple: "/logo-steersman.png" },
    openGraph: {
      type: "website",
      siteName: dict.brand.name,
      images: [{ url: "/logo-steersman.png" }],
      locale: loc === "vi" ? "vi_VN" : "en_US",
    },
    robots: { index: true, follow: true },
  };
}

export default async function LocaleLayout({
  children,
  params,
}: {
  children: React.ReactNode;
  params: Promise<{ locale: string }>;
}) {
  const { locale } = await params;
  if (!isLocale(locale)) notFound();
  const dict = getDictionary(locale);

  return (
    <html lang={locale} className={`${geist.variable} ${bronco.variable}`}>
      <body>
        <a href="#main" className="skip-link">
          Skip to content
        </a>
        <AgeGate dict={dict} />
        <Header dict={dict} locale={locale} />
        <main id="main">{children}</main>
        <Footer dict={dict} locale={locale} />
        <CookieConsent dict={dict} locale={locale} />
        <Analytics />
      </body>
    </html>
  );
}
