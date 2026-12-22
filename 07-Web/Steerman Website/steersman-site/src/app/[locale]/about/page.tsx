import Link from "next/link";
import type { Metadata } from "next";
import { isLocale, pick, type Locale } from "@/i18n/config";
import { getDictionary } from "@/i18n/dictionaries";
import { pageMetadata } from "@/lib/seo";
import { story, values } from "@/lib/content/story";
import { awards } from "@/lib/content/awards";
import { siteSettings } from "@/lib/content/site";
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
    path: "/about",
    title: dict.about.title,
    description: pick(story.paragraphs[0], loc) ?? dict.brand.tagline,
  });
}

export default async function AboutPage({ params }: { params: Promise<{ locale: string }> }) {
  const { locale: raw } = await params;
  const locale: Locale = isLocale(raw) ? raw : "en";
  const dict = getDictionary(locale);

  return (
    <>
      <PageHero
        kicker={`${dict.sections.story} · est. ${siteSettings.foundedYear}`}
        title={pick(story.heading, locale) ?? dict.about.title}
        tone="ink"
      />

      <section>
        <div className="shell">
          <div className="split">
            <div className="flow">
              {story.paragraphs.map((p, i) => (
                <p key={i} className={i === 0 ? "lede" : undefined}>
                  {pick(p, locale)}
                </p>
              ))}
              {/* "150+ venues" claim intentionally omitted until owner re-confirms. */}
            </div>
            <div className="card-grid">
              {values.map((v, i) => (
                <div className="panel" key={i}>
                  <h3 style={{ marginBottom: "0.4rem" }}>{pick(v.title, locale)}</h3>
                  <p style={{ margin: 0 }}>{pick(v.body, locale)}</p>
                </div>
              ))}
            </div>
          </div>
        </div>
      </section>

      <section className="tone-ink">
        <div className="shell">
          <div className="section-head">
            <p className="kicker">{dict.about.awardsTitle}</p>
            <h2 style={{ margin: 0 }}>{dict.sections.awards}</h2>
            <hr className="rule" />
          </div>
          <div className="card-grid grid-3">
            {awards.map((a) => (
              <div className="panel" key={a.id}>
                <span className="display" style={{ fontSize: "2.2rem", color: "var(--yellow)" }}>
                  {a.year}
                </span>
                <h3 style={{ margin: "0.4rem 0 0.2rem" }}>{a.title}</h3>
                <p style={{ margin: 0 }}>{pick(a.result, locale)}</p>
                <p className="muted" style={{ margin: 0 }}>{a.organisation}</p>
                {a.sourceUrl && (
                  <a href={a.sourceUrl} target="_blank" rel="noopener noreferrer" className="textlink" style={{ fontSize: "0.8rem" }}>
                    Source
                  </a>
                )}
              </div>
            ))}
          </div>
          <div className="btn-row" style={{ marginTop: "2.5rem" }}>
            <Link href={`/${locale}/drinks`} className="btn btn--primary">
              {dict.cta.viewAllDrinks}
            </Link>
            <Link href={`/${locale}/taproom`} className="btn btn--ghost">
              {dict.cta.visitTaproom}
            </Link>
          </div>
        </div>
      </section>
    </>
  );
}
