import type { Metadata } from "next";
import { isLocale, type Locale } from "@/i18n/config";
import { getDictionary } from "@/i18n/dictionaries";
import { pageMetadata } from "@/lib/seo";
import PageHero from "@/components/PageHero";
import LeadForm from "@/components/LeadForm";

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
    path: "/beer-club",
    title: dict.club.title,
    description: dict.club.intro,
  });
}

export default async function BeerClubPage({ params }: { params: Promise<{ locale: string }> }) {
  const { locale: raw } = await params;
  const locale: Locale = isLocale(raw) ? raw : "en";
  const dict = getDictionary(locale);

  return (
    <>
      <PageHero kicker={dict.sections.club} title={dict.club.title} intro={dict.club.intro} tone="ink" />
      <section>
        <div className="shell" style={{ maxWidth: 680 }}>
          <div className="panel">
            <h2 style={{ marginTop: 0 }}>{dict.club.formTitle}</h2>
            <LeadForm variant="club" dict={dict} locale={locale} />
          </div>
        </div>
      </section>
    </>
  );
}
