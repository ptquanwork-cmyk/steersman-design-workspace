import type { Metadata } from "next";
import { isLocale, pick, type Locale } from "@/i18n/config";
import { getDictionary } from "@/i18n/dictionaries";
import { pageMetadata, jsonLd, SITE_URL } from "@/lib/seo";
import { jobs } from "@/lib/content/jobs";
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
    path: "/careers",
    title: dict.careers.title,
    description: dict.careers.intro,
  });
}

export default async function CareersPage({ params }: { params: Promise<{ locale: string }> }) {
  const { locale: raw } = await params;
  const locale: Locale = isLocale(raw) ? raw : "en";
  const dict = getDictionary(locale);
  const careersEmail = siteSettings.contact.careersEmail;

  const jobLd = jobs.map((j) => ({
    "@context": "https://schema.org",
    "@type": "JobPosting",
    title: pick(j.title, locale),
    description: pick(j.summary, locale),
    employmentType: pick(j.type, locale),
    hiringOrganization: { "@type": "Organization", name: "Steersman Brewery", sameAs: `${SITE_URL}/${locale}` },
    jobLocation: {
      "@type": "Place",
      address: { "@type": "PostalAddress", addressLocality: "Ho Chi Minh City", addressCountry: "VN" },
    },
    datePosted: "2026-06-01",
    directApply: true,
  }));

  function mailto(subject: string) {
    return `mailto:${careersEmail}?subject=${encodeURIComponent(subject)}`;
  }

  return (
    <>
      {jobLd.map((ld, i) => (
        <script key={i} type="application/ld+json" dangerouslySetInnerHTML={{ __html: jsonLd(ld) }} />
      ))}
      <PageHero kicker={dict.sections.careers} title={dict.careers.title} intro={dict.careers.intro} />

      <section>
        <div className="shell">
          <div className="section-head">
            <h2 style={{ margin: 0 }}>{dict.careers.openRoles}</h2>
            <hr className="rule" />
          </div>

          {jobs.length > 0 ? (
            <div className="card-grid grid-2">
              {jobs.map((j) => (
                <article className="panel" key={j.slug}>
                  <div className="eyebrow-row">
                    <h3 style={{ margin: 0 }}>{pick(j.title, locale)}</h3>
                    <span className="badge">{pick(j.type, locale)}</span>
                  </div>
                  <p className="muted">{pick(j.location, locale)}</p>
                  <p>{pick(j.summary, locale)}</p>
                  <ul>
                    {j.responsibilities.map((r, i) => (
                      <li key={i}>{pick(r, locale)}</li>
                    ))}
                  </ul>
                  <a href={mailto(`Application: ${pick(j.title, "en")}`)} className="btn btn--primary btn--sm">
                    {dict.careers.apply}
                  </a>
                </article>
              ))}
            </div>
          ) : (
            <p className="lede muted">{dict.careers.noRoles}</p>
          )}

          <div className="panel" style={{ marginTop: "2rem", textAlign: "center" }}>
            <p style={{ margin: 0 }}>
              {dict.careers.emailUs}{" "}
              <a href={mailto("Working at Steersman")} className="textlink">
                {careersEmail}
              </a>
            </p>
          </div>
        </div>
      </section>
    </>
  );
}
