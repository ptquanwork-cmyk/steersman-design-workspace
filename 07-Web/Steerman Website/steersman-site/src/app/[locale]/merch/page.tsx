import Link from "next/link";
import type { Metadata } from "next";
import { isLocale, type Locale } from "@/i18n/config";
import { getDictionary } from "@/i18n/dictionaries";
import { pageMetadata } from "@/lib/seo";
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
    path: "/merch",
    title: `${dict.merch.title} — ${dict.merch.comingSoon}`,
    description: dict.merch.body,
  });
}

export default async function MerchPage({ params }: { params: Promise<{ locale: string }> }) {
  const { locale: raw } = await params;
  const locale: Locale = isLocale(raw) ? raw : "en";
  const dict = getDictionary(locale);

  return (
    <>
      <PageHero kicker={dict.merch.comingSoon} title={dict.merch.title} tone="ink" />
      <section>
        <div className="shell center" style={{ maxWidth: 620 }}>
          <p className="display" style={{ fontSize: "clamp(3rem,10vw,6rem)", color: "var(--yellow-deep)" }}>
            {dict.merch.comingSoon}
          </p>
          <p className="lede" style={{ margin: "0 auto 2rem" }}>
            {dict.merch.body}
          </p>
          <Link href={`/${locale}/beer-club`} className="btn btn--primary">
            {dict.cta.joinClub}
          </Link>
        </div>
      </section>
    </>
  );
}
