import type { Metadata } from "next";
import { isLocale, type Locale } from "@/i18n/config";
import { getDictionary } from "@/i18n/dictionaries";
import { pageMetadata } from "@/lib/seo";
import { drinks } from "@/lib/content/drinks";
import { pick } from "@/i18n/config";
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
    path: "/wholesale",
    title: dict.wholesale.title,
    description: dict.wholesale.intro,
  });
}

export default async function WholesalePage({ params }: { params: Promise<{ locale: string }> }) {
  const { locale: raw } = await params;
  const locale: Locale = isLocale(raw) ? raw : "en";
  const dict = getDictionary(locale);
  const distributed = drinks.filter((d) => d.available === "distributed");

  return (
    <>
      <PageHero kicker={dict.sections.wholesale} title={dict.wholesale.title} intro={dict.wholesale.intro} tone="yellow" />
      <section>
        <div className="shell">
          <div className="split split--media-first">
            <div className="panel">
              <h2 style={{ marginTop: 0 }}>{dict.wholesale.formTitle}</h2>
              <LeadForm variant="wholesale" dict={dict} locale={locale} />
            </div>
            <div className="flow">
              <h3>{dict.drinks.filterBeer} & {dict.drinks.filterSoda}</h3>
              <ul className="tag-list">
                {distributed.map((d) => (
                  <li key={d.slug} className="badge" style={{ borderColor: "var(--ink)" }}>
                    {d.name}
                  </li>
                ))}
              </ul>
              <p className="muted">{pick({ en: "Available in 200ml, 330ml and 900ml. Tell us what you need.", vi: "Có sẵn 200ml, 330ml và 900ml. Hãy cho chúng tôi biết nhu cầu của bạn." }, locale)}</p>
            </div>
          </div>
        </div>
      </section>
    </>
  );
}
