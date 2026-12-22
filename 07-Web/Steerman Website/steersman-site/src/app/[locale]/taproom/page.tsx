import Link from "next/link";
import type { Metadata } from "next";
import { isLocale, pick, type Locale } from "@/i18n/config";
import { getDictionary } from "@/i18n/dictionaries";
import { pageMetadata, jsonLd, SITE_URL } from "@/lib/seo";
import { siteSettings, taproom, openingHours } from "@/lib/content/site";
import PageHero from "@/components/PageHero";
import OpenStatus from "@/components/OpenStatus";
import HoursList from "@/components/HoursList";

export async function generateMetadata({
  params,
}: {
  params: Promise<{ locale: string }>;
}): Promise<Metadata> {
  const { locale } = await params;
  const loc: Locale = isLocale(locale) ? locale : "en";
  const dict = getDictionary(loc);
  return pageMetadata({
    locale: loc,
    path: "/taproom",
    title: dict.taproom.title,
    description: pick(taproom.intro, loc) ?? dict.taproom.intro,
  });
}

export default async function TaproomPage({
  params,
}: {
  params: Promise<{ locale: string }>;
}) {
  const { locale: raw } = await params;
  const locale: Locale = isLocale(raw) ? raw : "en";
  const dict = getDictionary(locale);
  const { address, contact } = siteSettings;

  // LocalBusiness structured data with opening hours (plan §71).
  const dayName = [
    "Sunday",
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
  ];
  const ld = {
    "@context": "https://schema.org",
    "@type": "BarOrPub",
    name: siteSettings.name,
    image: `${SITE_URL}${siteSettings.logo}`,
    telephone: contact.phoneE164,
    url: `${SITE_URL}/${locale}/taproom`,
    address: {
      "@type": "PostalAddress",
      streetAddress: address.line1,
      addressLocality: address.city,
      addressCountry: "VN",
    },
    geo: { "@type": "GeoCoordinates", latitude: address.lat, longitude: address.lng },
    openingHoursSpecification: openingHours
      .filter((h) => !h.closed)
      .map((h) => ({
        "@type": "OpeningHoursSpecification",
        dayOfWeek: `https://schema.org/${dayName[h.day]}`,
        opens: h.open,
        closes: h.close,
      })),
  };

  return (
    <>
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: jsonLd(ld) }} />
      <PageHero kicker={dict.sections.taproom} title={dict.taproom.title} intro={dict.taproom.intro} />

      <section>
        <div className="shell">
          <div className="split">
            <div className="flow">
              <p className="lede">{pick(taproom.intro, locale)}</p>
              <div className="card-grid grid-2">
                {taproom.highlights.map((h, i) => (
                  <div className="panel" key={i}>
                    <strong>{pick(h, locale)}</strong>
                  </div>
                ))}
              </div>
              <h3>{dict.taproom.contact}</h3>
              <p className="stack-sm">
                <span>
                  <strong>{dict.taproom.address}:</strong> {address.full}
                </span>
                <a href={`tel:${contact.phoneE164}`}>
                  <strong>{dict.contact.callTitle}:</strong> {contact.phone}
                </a>
                <a href={`mailto:${contact.infoEmail}`}>
                  <strong>{dict.contact.emailTitle}:</strong> {contact.infoEmail}
                </a>
                <a href={contact.instagramUrl} target="_blank" rel="noopener noreferrer">
                  Instagram: @{contact.instagram}
                </a>
              </p>
              <div className="btn-row">
                <a href={address.mapsUrl} target="_blank" rel="noopener noreferrer" className="btn btn--primary">
                  {dict.cta.getDirections}
                </a>
                <a href={contact.instagramUrl} target="_blank" rel="noopener noreferrer" className="btn btn--ghost">
                  {dict.cta.messageInstagram}
                </a>
              </div>
            </div>

            <div className="flow">
              <div className="panel">
                <div className="eyebrow-row" style={{ marginBottom: "0.8rem" }}>
                  <h3 style={{ margin: 0 }}>{dict.taproom.hours}</h3>
                  <OpenStatus
                    locale={locale}
                    labels={{ open: dict.taproom.openNow, closed: dict.taproom.closedNow }}
                  />
                </div>
                <HoursList locale={locale} />
              </div>
              <div className="media-frame">
                <iframe
                  className="map-embed"
                  title="Steersman Brewery map"
                  loading="lazy"
                  referrerPolicy="no-referrer-when-downgrade"
                  src={`https://maps.google.com/maps?q=${encodeURIComponent(
                    address.embedQuery,
                  )}&output=embed`}
                />
              </div>
            </div>
          </div>
        </div>
      </section>
    </>
  );
}
