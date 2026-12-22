"use client";

import { useState } from "react";
import type { Drink } from "@/lib/content/types";
import type { Locale } from "@/i18n/config";
import type { Dictionary } from "@/i18n/dictionaries";
import DrinkCard from "./DrinkCard";

type Filter = "all" | "beer" | "soda";

export default function DrinksFilter({
  drinks,
  locale,
  dict,
}: {
  drinks: Drink[];
  locale: Locale;
  dict: Dictionary;
}) {
  const [filter, setFilter] = useState<Filter>("all");
  const shown = filter === "all" ? drinks : drinks.filter((d) => d.category === filter);

  const options: { key: Filter; label: string }[] = [
    { key: "all", label: dict.drinks.filterAll },
    { key: "beer", label: dict.drinks.filterBeer },
    { key: "soda", label: dict.drinks.filterSoda },
  ];

  return (
    <>
      <div className="btn-row" role="group" aria-label="Filter drinks" style={{ marginBottom: "2rem" }}>
        {options.map((o) => (
          <button
            key={o.key}
            type="button"
            className={`btn btn--sm ${filter === o.key ? "btn--primary" : "btn--ghost"}`}
            aria-pressed={filter === o.key}
            onClick={() => setFilter(o.key)}
          >
            {o.label}
          </button>
        ))}
      </div>
      <div className="lineup-grid">
        {shown.map((d) => (
          <DrinkCard key={d.slug} drink={d} locale={locale} dict={dict} />
        ))}
      </div>
    </>
  );
}
