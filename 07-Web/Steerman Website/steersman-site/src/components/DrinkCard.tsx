import Link from "next/link";
import Image from "next/image";
import type { CSSProperties } from "react";
import type { Drink } from "@/lib/content/types";
import { abvLabel } from "@/lib/content/drinks";
import { pick, type Locale } from "@/i18n/config";
import type { Dictionary } from "@/i18n/dictionaries";

export default function DrinkCard({
  drink,
  locale,
  dict,
}: {
  drink: Drink;
  locale: Locale;
  dict: Dictionary;
}) {
  const style = {
    "--accent": drink.accent,
    "--accent-ink": drink.accentInk,
  } as CSSProperties;
  const abv = abvLabel(drink, locale);

  return (
    <Link
      href={`/${locale}/drinks/${drink.slug}`}
      className="drink-card"
      style={style}
      aria-label={`${drink.name} — ${pick(drink.style, locale)}`}
    >
      {drink.available === "taproom" && (
        <span className="badge badge--solid exclusive-tag">{dict.menu.taproomExclusive}</span>
      )}
      <div className="drink-card__media">
        {drink.image ? (
          <Image
            src={drink.image}
            alt={`${drink.name} ${pick(drink.style, locale)}`}
            width={420}
            height={560}
            sizes="(max-width: 720px) 45vw, 260px"
          />
        ) : (
          <span className="drink-card__placeholder" aria-hidden="true">
            {drink.name
              .split(" ")
              .map((w) => w[0])
              .join("")}
          </span>
        )}
      </div>
      <div className="drink-card__body">
        <span className="drink-card__name">{drink.name}</span>
        <span className="drink-card__style">{pick(drink.style, locale)}</span>
        <span className="drink-card__meta">
          {abv && <span>{abv}</span>}
          {drink.ibu !== null && <span>{drink.ibu} IBU</span>}
        </span>
      </div>
    </Link>
  );
}
