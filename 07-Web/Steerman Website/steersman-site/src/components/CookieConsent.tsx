"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import type { Dictionary } from "@/i18n/dictionaries";
import type { Locale } from "@/i18n/config";

const COOKIE = "sm_consent";

/**
 * Cookie consent (plan §62). Analytics (GA4/Meta Pixel) only load after the
 * visitor accepts. Choice is stored in `sm_consent` = "granted" | "denied".
 */
export default function CookieConsent({
  dict,
  locale,
}: {
  dict: Dictionary;
  locale: Locale;
}) {
  const [decided, setDecided] = useState<boolean | null>(null);
  const t = dict.cookies;

  useEffect(() => {
    const set = document.cookie.split("; ").some((c) => c.startsWith(`${COOKIE}=`));
    setDecided(set);
  }, []);

  function choose(granted: boolean) {
    const oneYear = 60 * 60 * 24 * 365;
    document.cookie = `${COOKIE}=${granted ? "granted" : "denied"}; path=/; max-age=${oneYear}; samesite=lax`;
    setDecided(true);
    window.dispatchEvent(
      new CustomEvent("sm-consent", { detail: { granted } }),
    );
  }

  if (decided === null || decided === true) return null;

  return (
    <div className="cookie-bar" role="region" aria-label={t.title}>
      <p>{t.body}</p>
      <div className="cookie-bar__actions">
        <Link href={`/${locale}/privacy`} className="btn btn--ghost btn--sm">
          {t.manage}
        </Link>
        <button type="button" className="btn btn--sm" onClick={() => choose(false)}>
          {t.reject}
        </button>
        <button type="button" className="btn btn--primary btn--sm" onClick={() => choose(true)}>
          {t.accept}
        </button>
      </div>
    </div>
  );
}
