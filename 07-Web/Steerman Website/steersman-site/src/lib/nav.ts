import type { Dictionary } from "@/i18n/dictionaries";

export interface NavLink {
  href: string; // path WITHOUT locale prefix, e.g. "/menu"
  label: string;
}

/** Primary nav (plan §14): Taproom, Menu, Drinks, Events, About, Wholesale. */
export function primaryNav(dict: Dictionary): NavLink[] {
  return [
    { href: "/taproom", label: dict.nav.taproom },
    { href: "/menu", label: dict.nav.menu },
    { href: "/drinks", label: dict.nav.drinks },
    { href: "/events", label: dict.nav.events },
    { href: "/about", label: dict.nav.about },
    { href: "/wholesale", label: dict.nav.wholesale },
  ];
}

/** Secondary nav: Beer Club, Merch, Blog, Careers, Contact. */
export function secondaryNav(dict: Dictionary): NavLink[] {
  return [
    { href: "/beer-club", label: dict.nav.beerClub },
    { href: "/merch", label: dict.nav.merch },
    { href: "/blog", label: dict.nav.blog },
    { href: "/careers", label: dict.nav.careers },
    { href: "/contact", label: dict.nav.contact },
  ];
}
