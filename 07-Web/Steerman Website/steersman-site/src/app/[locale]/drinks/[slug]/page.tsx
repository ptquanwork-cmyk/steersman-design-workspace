import Link from "next/link";
import Image from "next/image";
import type { Metadata } from "next";
import type { CSSProperties } from "react";
import { notFound } from "next/navigation";
import { isLocale, pick, type Locale } from "@/i18n/config";
import { getDictionary } from "@/i18n/dictionaries";
import { pageMetadata, jsonLd, SITE_URL } from "@/lib/seo";
import { drinks, getDrink, abvLabel, formatPrice } from "@/lib/content/drinks";

export function generateStaticParams() {
  return drinks.map((d) => ({ slug: d.slug }));
}

export async function generateMetadata({
  params,
}: {
  params: Promise<{ locale: string; slug: string }>;
}): Promise<Metadata> {
  const { locale, slug } = await params;
  const loc: Locale = isLocale(locale) ? locale : "en";
  const dict = getDictionary(loc);
  const drink = getDrink(slug);
  if (!drink) return {};
  return pageMetadata({
    locale: loc,
    path: `/drinks/${slug}`,
    title: `${drink.name} — ${pick(drink.style, loc)}`,
    description: pick(drink.tagline, loc) ?? dict.drinks.intro,
    image: drink.image ?? "/logo-steersman.png",
  });
}

export default async function DrinkPage({
  params,
}: {
  params: Promise<{ locale: string; slug: string }>;
}) {
  const { locale: raw, slug } = await params;
  const locale: Locale = isLocale(raw) ? raw : "en";
  const dict = getDictionary(locale);
  const drink = getDrink(slug);
  if (!drink) notFound();

  const abv = abvLabel(drink, locale);
  const accentStyle = {
    "--accent": drink.accent,
    "--accent-ink": drink.accentInk,
  } as CSSProperties;

  const sizeLabels = [dict.menu.sizeHeaders.s, dict.menu.sizeHeaders.m, dict.menu.sizeHeaders.l];
  const prices = drink.prices
    .map((p, i) => ({ label: sizeLabels[i], price: formatPrice(p) }))
    .filter((x) => x.price);

  // Product structured data (plan §71).
  const productLd = {
    "@context": "https://schema.org",
    "@type": "Product",
    name: `Steersman ${drink.name}`,
    category: drink.category === "beer" ? "Beer" : drink.category === "soda" ? "Hard Soda" : "Seltzer",
    brand: { "@type": "Brand", name: "Steersman Brewery" },
    description: pick(drink.tagline, locale),
    ...(drink.image ? { image: `${SITE_URL}${drink.image}` } : {}),
  };

  const related = drinks
    .filter((d) => d.category === drink.category && d.slug !== drink.slug && d.image)
    .slice(0, 4);

  return (
    <div style={accentStyle}>
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: jsonLd(productLd) }} />

      <section
        className="page-hero"
        style={{
          background:
            "linear-gradient(180deg, color-mix(in srgb, var(--accent) 30%, var(--cream)) 0%, var(--cream) 100%)",
        }}
      >
        <div className="shell">
          <Link href={`/${locale}/drinks`} className="textlink">
            ← {dict.cta.backToDrinks}
          </Link>
          <div className="split" style={{ marginTop: "1.5rem" }}>
            <div
              className="media-frame"
              style={{
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                aspectRatio: "1 / 1",
                background:
                  "radial-gradient(circle at 50% 75%, color-mix(in srgb, var(--accent) 55%, transparent), transparent 70%), var(--paper)",
              }}
            >
              {drink.image ? (
                <Image
                  src={drink.image}
                  alt={`${drink.name} ${pick(drink.style, locale)}`}
                  width={520}
                  height={700}
                  style={{ height: "82%", width: "auto", objectFit: "contain" }}
                  priority
                />
              ) : (
                <span className="drink-card__placeholder" style={{ fontSize: "6rem" }}>
                  {drink.name.split(" ").map((w) => w[0]).join("")}
                </span>
              )}
            </div>
            <div>
              {drink.available === "taproom" && (
                <span className="badge badge--solid">{dict.menu.taproomExclusive}</span>
              )}
              <h1 style={{ marginTop: "0.6rem" }}>{drink.name}</h1>
              <p className="lede" style={{ fontWeight: 600 }}>
                {pick(drink.style, locale)}
              </p>
              <p className="lede">{pick(drink.tagline, locale)}</p>

              <div className="spec-grid" style={{ marginTop: "1.5rem", maxWidth: 420 }}>
                {abv && (
                  <div>
                    <div className="k">{dict.menu.abv}</div>
                    <div className="v">{abv}</div>
                  </div>
                )}
                {drink.ibu !== null && (
                  <div>
                    <div className="k">{dict.menu.ibu}</div>
                    <div className="v">{drink.ibu}</div>
                  </div>
                )}
              </div>

              {prices.length > 0 && (
                <div style={{ marginTop: "1.2rem" }}>
                  <p className="k" style={{ textTransform: "uppercase", letterSpacing: "0.08em", fontSize: "0.75rem" }}>
                    {dict.menu.sizes}
                  </p>
                  <div className="btn-row">
                    {prices.map((p) => (
                      <span className="badge" key={p.label}>
                        {p.label} · {p.price}
                      </span>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>
      </section>

      <section>
        <div className="shell">
          <div className="split">
            <div className="flow">
              <h2>{dict.drinks.tasting}</h2>
              <div className="card-grid">
                <div className="panel">
                  <p className="k">{dict.drinks.aroma}</p>
                  <p style={{ margin: 0 }}>{pick(drink.tasting.aroma, locale)}</p>
                </div>
                <div className="panel">
                  <p className="k">{dict.drinks.flavor}</p>
                  <p style={{ margin: 0 }}>{pick(drink.tasting.flavor, locale)}</p>
                </div>
                <div className="panel">
                  <p className="k">{dict.drinks.mouthfeel}</p>
                  <p style={{ margin: 0 }}>{pick(drink.tasting.mouthfeel, locale)}</p>
                </div>
              </div>
            </div>
            <div className="flow">
              <h3>{dict.drinks.availability}</h3>
              <p>
                {drink.available === "taproom"
                  ? dict.drinks.availTaproom
                  : dict.drinks.availDistributed}
              </p>
              {drink.pairing && (
                <>
                  <h3>{dict.drinks.pairs}</h3>
                  <p>{pick(drink.pairing, locale)}</p>
                </>
              )}
              <div className="btn-row" style={{ marginTop: "1rem" }}>
                <Link href={`/${locale}/menu`} className="btn btn--primary">
                  {dict.cta.seeMenu}
                </Link>
                <Link href={`/${locale}/taproom`} className="btn btn--ghost">
                  {dict.cta.visitTaproom}
                </Link>
              </div>
            </div>
          </div>
        </div>
      </section>

      {related.length > 0 && (
        <section className="tone-paper">
          <div className="shell">
            <div className="section-head">
              <h2 style={{ margin: 0 }}>
                {drink.category === "beer" ? dict.sections.craftBeer : dict.sections.hardSoda}
              </h2>
              <hr className="rule" />
            </div>
            <div className="lineup-grid">
              {related.map((d) => {
                const s = { "--accent": d.accent, "--accent-ink": d.accentInk } as CSSProperties;
                return (
                  <Link
                    key={d.slug}
                    href={`/${locale}/drinks/${d.slug}`}
                    className="drink-card"
                    style={s}
                  >
                    <div className="drink-card__media">
                      <Image src={d.image as string} alt={d.name} width={300} height={400} />
                    </div>
                    <div className="drink-card__body">
                      <span className="drink-card__name">{d.name}</span>
                      <span className="drink-card__style">{pick(d.style, locale)}</span>
                    </div>
                  </Link>
                );
              })}
            </div>
          </div>
        </section>
      )}
    </div>
  );
}
