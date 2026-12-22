import Link from "next/link";
import Image from "next/image";
import type { Dictionary } from "@/i18n/dictionaries";
import type { Locale } from "@/i18n/config";
import { primaryNav, secondaryNav } from "@/lib/nav";
import { siteSettings } from "@/lib/content/site";

export default function Footer({ dict, locale }: { dict: Dictionary; locale: Locale }) {
  const { contact, address } = siteSettings;
  const explore = [...primaryNav(dict), ...secondaryNav(dict)];

  return (
    <>
      <div className="responsible-strip">
        {dict.footer.responsible} · {dict.footer.ageNotice}
      </div>
      <footer className="site-footer">
        <div className="shell">
          <div className="footer-grid">
            <div className="footer-col">
              <span className="brand" style={{ color: "var(--cream)" }}>
                <Image src="/logo-steersman.png" alt="" width={44} height={44} />
                Steersman
              </span>
              <p style={{ marginTop: "1rem" }}>{dict.brand.tagline}</p>
              <p>{dict.footer.madeIn}</p>
            </div>

            <div className="footer-col">
              <h4>{dict.footer.visit}</h4>
              <p>{address.line1}</p>
              <p>
                {address.ward}, {address.city}
              </p>
              <a href={`tel:${contact.phoneE164}`}>{contact.phone}</a>
              <a href={address.mapsUrl} target="_blank" rel="noopener noreferrer">
                {dict.cta.getDirections}
              </a>
            </div>

            <div className="footer-col">
              <h4>{dict.footer.explore}</h4>
              {explore.map((l) => (
                <Link key={l.href} href={`/${locale}${l.href}`}>
                  {l.label}
                </Link>
              ))}
            </div>

            <div className="footer-col">
              <h4>{dict.footer.connect}</h4>
              <a href={contact.instagramUrl} target="_blank" rel="noopener noreferrer">
                Instagram @{contact.instagram}
              </a>
              <a href={`mailto:${contact.infoEmail}`}>{contact.infoEmail}</a>
              <a href={`mailto:${contact.salesEmail}`}>{contact.salesEmail}</a>
              <h4 style={{ marginTop: "1.4rem" }}>{dict.footer.legal}</h4>
              <Link href={`/${locale}/privacy`}>{dict.footer.privacy}</Link>
            </div>
          </div>

          <div className="footer-bottom">
            <span>
              © {new Date().getFullYear()} Steersman Brewery. {dict.footer.rights}
            </span>
            <span>{dict.footer.ageNotice}</span>
          </div>
        </div>
      </footer>
    </>
  );
}
