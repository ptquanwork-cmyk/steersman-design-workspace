"use client";

import { useEffect, useState } from "react";
import { openingHours } from "@/lib/content/site";
import { pick, type Locale } from "@/i18n/config";

export default function HoursList({ locale }: { locale: Locale }) {
  const [todayDay, setTodayDay] = useState<number | null>(null);

  useEffect(() => {
    const now = new Date();
    const ict = new Date(now.getTime() + (7 * 60 + now.getTimezoneOffset()) * 60_000);
    setTodayDay(ict.getDay());
  }, []);

  // Display Monday-first.
  const ordered = [...openingHours].sort((a, b) => ((a.day + 6) % 7) - ((b.day + 6) % 7));

  return (
    <ul className="hours-list">
      {ordered.map((h) => (
        <li key={h.day} data-today={todayDay === h.day}>
          <span className="day">{pick(h.label, locale)}</span>
          <span>{h.closed ? "—" : `${h.open} – ${h.close}`}</span>
        </li>
      ))}
    </ul>
  );
}
