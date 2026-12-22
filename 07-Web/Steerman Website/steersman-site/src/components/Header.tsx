"use client";

import { useState } from "react";
import Link from "next/link";
import Image from "next/image";
import { usePathname } from "next/navigation";
import type { Dictionary } from "@/i18n/dictionaries";
import { locales, localeLabels, type Locale } from "@/i18n/config";
import { primaryNav, secondaryNav } from "@/lib/nav";

export default function Header({ dict, locale }: { dict: Dictionary; locale: Locale }) {
  const [open, setOpen] = useState(false);
  const pathname = usePathname() ?? `/${locale}`;
  const primary = primaryNav(dict);
  const secondary = secondaryNav(dict);

  // Path without the locale prefix, for active-state + locale switching.
  const stripped = pathname.replace(/^\/(en|vi)/, "") || "/";

  const isActive = (href: string) =>
    href === "/" ? stripped === "/" : stripped === href || stripped.startsWith(`${href}/`);

  function switchHref(target: Locale) {
    return `/${target}${stripped === "/" ? "" : stripped}`;
  }

  function setLocaleCookie(target: Locale) {
    document.cookie = `NEXT_LOCALE=${target}; path=/; max-age=${60 * 60 * 24 * 365}; samesite=lax`;
  }

  return (
    <header className="site-header">
      <div className="shell site-header__bar">
        <Link href={`/${locale}`} className="brand" aria-label="Steersman Brewery — home">
          <Image src="/logo-steersman.png" alt="" width={40} height={40} priority />
          <span>Steersman</span>
        </Link>

        <nav className="nav-desktop" aria-label="Primary">
          {primary.map((l) => (
            <Link
              key={l.href}
              href={`/${locale}${l.href}`}
              aria-current={isActive(l.href) ? "page" : undefined}
            >
              {l.label}
            </Link>
          ))}
        </nav>

        <div className="header-actions">
          <div className="locale-switch" role="group" aria-label="Language">
            {locales.map((l) => (
              <Link
                key={l}
                href={switchHref(l)}
                hrefLang={l}
                aria-current={l === locale ? "true" : undefined}
                onClick={() => setLocaleCookie(l)}
              >
                {localeLabels[l]}
              </Link>
            ))}
          </div>
          <Link href={`/${locale}/taproom`} className="btn btn--primary btn--sm nav-desktop-cta">
            {dict.cta.visitTaproom}
          </Link>
          <button
            type="button"
            className="menu-toggle"
            aria-expanded={open}
            aria-controls="nav-drawer"
            onClick={() => setOpen(true)}
          >
            {dict.nav.more} ☰
          </button>
        </div>
      </div>

      {/* Mobile / overflow drawer */}
      <div className="nav-drawer" id="nav-drawer" data-open={open} aria-hidden={!open}>
        <div className="nav-drawer__top">
          <span className="brand">
            <Image src="/logo-steersman.png" alt="" width={36} height={36} />
            Steersman
          </span>
          <button
            type="button"
            className="menu-toggle"
            onClick={() => setOpen(false)}
            aria-label="Close menu"
          >
            ✕
          </button>
        </div>
        <nav aria-label="All pages" onClick={() => setOpen(false)}>
          {primary.map((l) => (
            <Link key={l.href} href={`/${locale}${l.href}`}>
              {l.label}
            </Link>
          ))}
          <div className="nav-drawer__group">
            <span>{dict.nav.more}</span>
            {secondary.map((l) => (
              <Link key={l.href} href={`/${locale}${l.href}`}>
                {l.label}
              </Link>
            ))}
          </div>
        </nav>
      </div>
    </header>
  );
}
