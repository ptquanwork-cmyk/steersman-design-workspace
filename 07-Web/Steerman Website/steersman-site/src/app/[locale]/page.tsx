import Link from "next/link";
import Image from "next/image";
import type { Metadata } from "next";
import { isLocale, pick, type Locale } from "@/i18n/config";
import { getDictionary } from "@/i18n/dictionaries";
import { pageMetadata, jsonLd, SITE_URL } from "@/lib/seo";
import { drinks, fleetDrinks, drinksByCategory, abvLabel, formatPrice } from "@/lib/content/drinks";
import { siteSettings, taproom } from "@/lib/content/site";
import { getActivePromotion } from "@/lib/content/promotions";
import { upcomingEvents } from "@/lib/content/events";
import { partners } from "@/lib/content/partners";
import { awards } from "@/lib/content/awards";
import { story } from "@/lib/content/story";
import { sortedPosts } from "@/lib/content/posts";
import { formatDateRange, formatDate } from "@/lib/format";
import DrinkCard from "@/components/DrinkCard";
import HeroReveal from "@/components/HeroReveal";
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
    path: "/",
    title: `${dict.brand.name} — ${dict.brand.tagline}`,
    description: dict.hero.subtitle,
  });
}

export default async function HomePage({ params }: { params: Promise<{ locale: string }> }) {
  const { locale: raw } = await params;
  const locale: Locale = isLocale(raw) ? raw : "en";
  const dict = getDictionary(locale);

  const promo = getActivePromotion();
  const events = upcomingEvents();
  const nextEvent = events[0];
  const beers = drinksByCategory("beer").filter((d) => d.image);
  const sodas = drinksByCategory("soda").filter((d) => d.image);
  const menuPreview = [...beers.slice(0, 2), ...sodas.slice(0, 2)];
  const posts = sortedPosts().slice(0, 2);

  // Structured data: brewery + local business (plan §71).
  const breweryLd = {
    "@context": "https://schema.org",
    "@type": ["Brewery", "BarOrPub"],
    name: siteSettings.name,
    url: `${SITE_URL}/${locale}`,
    logo: `${SITE_URL}${siteSettings.logo}`,
    image: `${SITE_URL}${siteSettings.logo}`,
    telephone: siteSettings.contact.phoneE164,
    foundingDate: String(siteSettings.foundedYear),
    address: {
      "@type": "PostalAddress",
      streetAddress: siteSettings.address.line1,
      addressLocality: siteSettings.address.city,
      addressCountry: "VN",
    },
    sameAs: [siteSettings.contact.instagramUrl],
  };

  return (
    <>
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: jsonLd(breweryLd) }}
      />

      {/* ====================================================== 1. HERO ===== */}
      <section className="hero">
        <HeroReveal images={fleetDrinks.map((d) => d.image as string)} />

        <div className="hero__inner">
          <p className="kicker">{dict.hero.kicker}</p>
          <h1>{dict.hero.title}</h1>
          <p className="hero__sub">{dict.hero.subtitle}</p>
          <div className="btn-row" style={{ marginTop: "1.5rem" }}>
            <Link href={`/${locale}/taproom`} className="btn btn--primary">
              {dict.cta.visitTaproom}
            </Link>
            <Link href={`/${locale}/wholesale`} className="btn btn--ghost">
              {dict.cta.wholesale}
            </Link>
          </div>
        </div>
      </section>

      {/* ============================================ 2. PROMOTION / EVENT === */}
      {(promo || nextEvent) && (
        <section className="tone-yellow">
          <div className="shell">
            <div className="split">
              <div>
                <p className="kicker">{dict.sections.onNow}</p>
                {promo ? (
                  <>
                    <h2>{pick(promo.title, locale)}</h2>
                    <p className="lede">{pick(promo.body, locale)}</p>
                    {promo.ctaHref && (
                      <Link href={`/${locale}${promo.ctaHref}`} className="btn btn--primary">
                        {promo.ctaLabel ? pick(promo.ctaLabel, locale) : dict.cta.readMore}
                      </Link>
                    )}
                  </>
                ) : (
                  nextEvent && (
                    <>
                      <h2>{pick(nextEvent.title, locale)}</h2>
                      <p className="muted" style={{ fontWeight: 600 }}>
                        {formatDateRange(nextEvent.startAt, nextEvent.endAt, locale)}
                      </p>
                      <p className="lede">{pick(nextEvent.summary, locale)}</p>
                      <Link href={`/${locale}/events`} className="btn btn--primary">
                        {dict.events.upcoming}
                      </Link>
                    </>
                  )
                )}
              </div>
              {promo && nextEvent && (
                <div className="panel">
                  <p className="kicker">{dict.events.upcoming}</p>
                  <h3>{pick(nextEvent.title, locale)}</h3>
                  <p style={{ fontWeight: 600 }}>{formatDateRange(nextEvent.startAt, nextEvent.endAt, locale)}</p>
                  <p>{pick(nextEvent.summary, locale)}</p>
                  <Link href={`/${locale}/events`} className="textlink">
                    {dict.events.title} →
                  </Link>
                </div>
              )}
            </div>
          </div>
        </section>
      )}

      {/* ============================================= 3. TAPROOM & HOURS ==== */}
      <section className="tone-ink">
        <div className="shell">
          <div className="split">
            <div>
              <p className="kicker">{dict.sections.taproom}</p>
              <h2>{dict.taproom.title}</h2>
              <p className="lede">{pick(taproom.intro, locale)}</p>
              <p style={{ fontWeight: 600 }}>
                {siteSettings.address.full}
              </p>
              <div className="btn-row" style={{ marginTop: "1.2rem" }}>
                <a href={siteSettings.address.mapsUrl} target="_blank" rel="noopener noreferrer" className="btn btn--primary">
                  {dict.cta.getDirections}
                </a>
                <a href={`tel:${siteSettings.contact.phoneE164}`} className="btn btn--ghost">
                  {dict.cta.callUs}
                </a>
              </div>
            </div>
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
          </div>
        </div>
      </section>

      {/* ================================================ 4. MENU PREVIEW ==== */}
      <section className="tone-paper">
        <div className="shell">
          <div className="section-head">
            <div className="eyebrow-row">
              <div>
                <p className="kicker">{dict.sections.menuPreview}</p>
                <h2 style={{ margin: 0 }}>{dict.menu.title}</h2>
              </div>
              <Link href={`/${locale}/menu`} className="textlink">
                {dict.cta.seeMenu} →
              </Link>
            </div>
            <hr className="rule" />
          </div>
          <div className="lineup-grid">
            {menuPreview.map((d) => (
              <DrinkCard key={d.slug} drink={d} locale={locale} dict={dict} />
            ))}
          </div>
          <p className="menu-note">{dict.menu.paymentNote}</p>
        </div>
      </section>

      {/* ================================================ 5. PRODUCT LINEUP == */}
      <section>
        <div className="shell">
          <div className="section-head">
            <div className="eyebrow-row">
              <div>
                <p className="kicker">{dict.sections.lineup}</p>
                <h2 style={{ margin: 0 }}>{dict.sections.craftBeer}</h2>
              </div>
              <Link href={`/${locale}/drinks`} className="textlink">
                {dict.cta.viewAllDrinks} →
              </Link>
            </div>
            <hr className="rule" />
          </div>
          <div className="lineup-grid">
            {beers.map((d) => (
              <DrinkCard key={d.slug} drink={d} locale={locale} dict={dict} />
            ))}
          </div>

          <div className="section-head" style={{ marginTop: "3rem" }}>
            <h2 style={{ margin: 0 }}>{dict.sections.hardSoda}</h2>
            <hr className="rule" />
          </div>
          <div className="lineup-grid">
            {sodas.map((d) => (
              <DrinkCard key={d.slug} drink={d} locale={locale} dict={dict} />
            ))}
          </div>
        </div>
      </section>

      {/* ============================================ 6. STORY & AWARDS ====== */}
      <section className="tone-ink">
        <div className="shell">
          <div className="split">
            <div>
              <p className="kicker">{dict.sections.story}</p>
              <h2>{pick(story.heading, locale)}</h2>
              <p className="lede">{pick(story.paragraphs[0], locale)}</p>
              <Link href={`/${locale}/about`} className="btn btn--primary" style={{ marginTop: "0.5rem" }}>
                {dict.cta.readStory}
              </Link>
            </div>
            <div className="panel">
              <h3>{dict.sections.awards}</h3>
              {awards.map((a) => (
                <div className="award-row" key={a.id}>
                  <span className="year">{a.year}</span>
                  <span>
                    <strong>{a.title}</strong>
                    <br />
                    <span className="muted">
                      {pick(a.result, locale)} · {a.organisation}
                    </span>
                  </span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </section>

      {/* ================================================== 7. PARTNERS ====== */}
      <section className="tone-paper">
        <div className="shell">
          <div className="section-head">
            <p className="kicker">{dict.sections.partners}</p>
            <h2 style={{ margin: 0 }}>{dict.sections.partners}</h2>
            <hr className="rule" />
          </div>
          <div className="card-grid grid-2">
            {partners.map((p) => (
              <div className="panel" key={p.id}>
                <div className="eyebrow-row">
                  <h3 style={{ margin: 0 }}>{p.name}</h3>
                  <span className="badge">{pick(p.type, locale)}</span>
                </div>
                <p className="muted">{pick(p.area, locale)}</p>
                {p.spotlight && <p>{pick(p.spotlight, locale)}</p>}
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* ================================================= 8. WHOLESALE ====== */}
      <section className="tone-yellow">
        <div className="shell">
          <div className="split">
            <div>
              <p className="kicker">{dict.sections.wholesale}</p>
              <h2>{dict.wholesale.title}</h2>
              <p className="lede">{dict.wholesale.intro}</p>
            </div>
            <div className="center">
              <Link href={`/${locale}/wholesale`} className="btn" style={{ "--btn-bg": "var(--ink)", "--btn-fg": "var(--cream)" } as React.CSSProperties}>
                {dict.cta.becomePartner}
              </Link>
            </div>
          </div>
        </div>
      </section>

      {/* ====================================== 9. JOURNAL / CAREERS / CLUB == */}
      <section>
        <div className="shell">
          <div className="card-grid grid-3">
            <div className="panel">
              <p className="kicker">{dict.sections.journal}</p>
              {posts.map((post) => (
                <p key={post.slug} style={{ marginBottom: "0.6rem" }}>
                  <Link href={`/${locale}/blog/${post.slug}`} className="textlink">
                    {pick(post.title, locale)}
                  </Link>
                  <br />
                  <span className="muted" style={{ fontSize: "0.85rem" }}>
                    {formatDate(post.publishedAt, locale)}
                  </span>
                </p>
              ))}
              <Link href={`/${locale}/blog`} className="textlink">
                {dict.blog.title} →
              </Link>
            </div>
            <div className="panel">
              <p className="kicker">{dict.sections.club}</p>
              <h3>{dict.club.title}</h3>
              <p>{dict.club.intro}</p>
              <Link href={`/${locale}/beer-club`} className="btn btn--primary btn--sm">
                {dict.cta.joinClub}
              </Link>
            </div>
            <div className="panel">
              <p className="kicker">{dict.sections.careers}</p>
              <h3>{dict.careers.title}</h3>
              <p>{dict.careers.intro}</p>
              <Link href={`/${locale}/careers`} className="textlink">
                {dict.careers.openRoles} →
              </Link>
            </div>
          </div>
        </div>
      </section>
    </>
  );
}
