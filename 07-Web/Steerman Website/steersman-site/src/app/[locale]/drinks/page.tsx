import type { Metadata } from "next";
import { isLocale, type Locale } from "@/i18n/config";
import { getDictionary } from "@/i18n/dictionaries";
import { pageMetadata } from "@/lib/seo";
import { drinks } from "@/lib/content/drinks";
import PageHero from "@/components/PageHero";
import DrinksFilter from "@/components/DrinksFilter";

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
    path: "/drinks",
    title: dict.drinks.title,
    description: dict.drinks.intro,
  });
}

export default async function DrinksPage({ params }: { params: Promise<{ locale: string }> }) {
  const { locale: raw } = await params;
  const locale: Locale = isLocale(raw) ? raw : "en";
  const dict = getDictionary(locale);

  // Show beers + sodas (incl. taproom exclusives); hop water lives on the menu.
  const list = drinks.filter((d) => d.category !== "water");

  return (
    <>
      <PageHero kicker={dict.sections.lineup} title={dict.drinks.title} intro={dict.drinks.intro} />
      <section>
        <div className="shell">
          <DrinksFilter drinks={list} locale={locale} dict={dict} />
        </div>
      </section>
    </>
  );
}
