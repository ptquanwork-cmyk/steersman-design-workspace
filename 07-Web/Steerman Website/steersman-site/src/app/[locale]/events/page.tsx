import type { Metadata } from "next";
import { isLocale, pick, type Locale } from "@/i18n/config";
import { getDictionary } from "@/i18n/dictionaries";
import { pageMetadata, jsonLd, SITE_URL } from "@/lib/seo";
import { upcomingEvents, pastEvents } from "@/lib/content/events";
import type { EventItem } from "@/lib/content/types";
import { formatDateRange } from "@/lib/format";
import PageHero from "@/components/PageHero";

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
    path: "/events",
    title: dict.events.title,
    description: dict.events.intro,
  });
}

function EventCard({ event, locale, past }: { event: EventItem; locale: Locale; past?: boolean }) {
  return (
    <article className="panel" style={past ? { opacity: 0.72 } : undefined}>
      <p className="kicker">{formatDateRange(event.startAt, event.endAt, locale)}</p>
      <h3>{pick(event.title, locale)}</h3>
      <p className="muted">{pick(event.location, locale)}</p>
      <p>{pick(event.summary, locale)}</p>
      <p>{pick(event.body, locale)}</p>
    </article>
  );
}

export default async function EventsPage({ params }: { params: Promise<{ locale: string }> }) {
  const { locale: raw } = await params;
  const locale: Locale = isLocale(raw) ? raw : "en";
  const dict = getDictionary(locale);

  const upcoming = upcomingEvents();
  const past = pastEvents();

  const eventLd = upcoming.map((e) => ({
    "@context": "https://schema.org",
    "@type": "Event",
    name: pick(e.title, locale),
    startDate: e.startAt,
    endDate: e.endAt,
    eventStatus: "https://schema.org/EventScheduled",
    eventAttendanceMode: "https://schema.org/OfflineEventAttendanceMode",
    location: {
      "@type": "Place",
      name: pick(e.location, locale),
      address: "84 Pham Viet Chanh, Ho Chi Minh City",
    },
    description: pick(e.summary, locale),
    organizer: { "@type": "Organization", name: "Steersman Brewery", url: `${SITE_URL}/${locale}` },
  }));

  return (
    <>
      {eventLd.map((ld, i) => (
        <script key={i} type="application/ld+json" dangerouslySetInnerHTML={{ __html: jsonLd(ld) }} />
      ))}
      <PageHero kicker={dict.sections.taproom} title={dict.events.title} intro={dict.events.intro} />

      <section>
        <div className="shell">
          <div className="section-head">
            <h2 style={{ margin: 0 }}>{dict.events.upcoming}</h2>
            <hr className="rule" />
          </div>
          {upcoming.length > 0 ? (
            <div className="card-grid grid-2">
              {upcoming.map((e) => (
                <EventCard key={e.slug} event={e} locale={locale} />
              ))}
            </div>
          ) : (
            <p className="lede muted">{dict.events.none}</p>
          )}

          {past.length > 0 && (
            <>
              <div className="section-head" style={{ marginTop: "3rem" }}>
                <h2 style={{ margin: 0 }}>{dict.events.past}</h2>
                <hr className="rule" />
              </div>
              <div className="card-grid grid-2">
                {past.map((e) => (
                  <EventCard key={e.slug} event={e} locale={locale} past />
                ))}
              </div>
            </>
          )}
        </div>
      </section>
    </>
  );
}
