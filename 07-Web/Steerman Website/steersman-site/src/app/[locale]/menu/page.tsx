import type { Metadata } from "next";
import { isLocale, pick, type Locale } from "@/i18n/config";
import { getDictionary } from "@/i18n/dictionaries";
import { pageMetadata } from "@/lib/seo";
import { drinksByCategory, abvLabel, formatPrice } from "@/lib/content/drinks";
import type { Drink } from "@/lib/content/types";
import { siteSettings } from "@/lib/content/site";
import PageHero from "@/components/PageHero";
import MenuViewTracker from "@/components/MenuViewTracker";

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
    path: "/menu",
    title: dict.menu.title,
    description: dict.menu.intro,
    image: "/menu/current-menu.png",
  });
}

function MenuRow({ drink, locale, dict }: { drink: Drink; locale: Locale; dict: ReturnType<typeof getDictionary> }) {
  const abv = abvLabel(drink, locale);
  const specBits = [
    abv && `${dict.menu.abv} ${abv}`,
    drink.ibu !== null && `${dict.menu.ibu} ${drink.ibu}`,
  ].filter(Boolean);
  const prices = drink.prices
    .map((p, i) => ({ label: dict.menu.sizeHeaders[(["s", "m", "l"] as const)[i]], price: formatPrice(p) }))
    .filter((x) => x.price);

  return (
    <div className="menu-item">
      <span className="menu-item__name">
        {drink.name} <span style={{ fontSize: "0.7em", opacity: 0.7 }}>{pick(drink.style, locale)}</span>
        {drink.available === "taproom" && (
          <> · <span className="badge" style={{ fontSize: "0.6em" }}>{dict.menu.taproomExclusive}</span></>
        )}
      </span>
      <span className="menu-item__spec">{specBits.join(" · ")}</span>
      <span className="menu-item__prices">
        {prices.map((p) => (
          <span key={p.label}>
            {p.label} <b>{p.price}</b>
          </span>
        ))}
      </span>
    </div>
  );
}

export default async function MenuPage({ params }: { params: Promise<{ locale: string }> }) {
  const { locale: raw } = await params;
  const locale: Locale = isLocale(raw) ? raw : "en";
  const dict = getDictionary(locale);

  const beers = drinksByCategory("beer");
  const sodas = drinksByCategory("soda");
  const water = drinksByCategory("water");

  return (
    <>
      <MenuViewTracker />
      <PageHero kicker={siteSettings.address.full} title={dict.menu.title} intro={dict.menu.intro} />

      <section>
        <div className="shell">
          <p className="center muted" style={{ marginBottom: "2rem", letterSpacing: "0.1em" }}>
            {dict.menu.sizes}
          </p>
          <div className="menu-board">
            <div className="menu-col">
              <h3>{dict.sections.craftBeer}</h3>
              {beers.map((d) => (
                <MenuRow key={d.slug} drink={d} locale={locale} dict={dict} />
              ))}
            </div>
            <div className="menu-col">
              <h3>{dict.sections.hardSoda}</h3>
              {sodas.map((d) => (
                <MenuRow key={d.slug} drink={d} locale={locale} dict={dict} />
              ))}
            </div>
          </div>

          {water.length > 0 && (
            <div style={{ marginTop: "2.5rem" }}>
              <div className="menu-col">
                <h3>{dict.sections.nonAlcoholic}</h3>
                {water.map((d) => (
                  <MenuRow key={d.slug} drink={d} locale={locale} dict={dict} />
                ))}
              </div>
            </div>
          )}

          <p className="menu-note">{dict.menu.paymentNote}</p>
        </div>
      </section>
    </>
  );
}
