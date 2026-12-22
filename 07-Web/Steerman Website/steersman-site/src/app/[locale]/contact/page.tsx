import type { Metadata } from "next";
import { isLocale, type Locale } from "@/i18n/config";
import { getDictionary } from "@/i18n/dictionaries";
import { pageMetadata } from "@/lib/seo";
import { siteSettings } from "@/lib/content/site";
import PageHero from "@/components/PageHero";
import LeadForm from "@/components/LeadForm";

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
    path: "/contact",
    title: dict.contact.title,
    description: dict.contact.intro,
  });
}

export default async function ContactPage({ params }: { params: Promise<{ locale: string }> }) {
  const { locale: raw } = await params;
  const locale: Locale = isLocale(raw) ? raw : "en";
  const dict = getDictionary(locale);
  const { contact, address } = siteSettings;

  return (
    <>
      <PageHero kicker={dict.nav.contact} title={dict.contact.title} intro={dict.contact.intro} />
      <section>
        <div className="shell">
          <div className="split split--media-first">
            <div className="panel">
              <h2 style={{ marginTop: 0 }}>{dict.contact.formTitle}</h2>
              <LeadForm variant="contact" dict={dict} locale={locale} />
            </div>
            <div className="flow">
              <div className="panel">
                <h3 style={{ marginTop: 0 }}>{dict.contact.visit}</h3>
                <p>{address.full}</p>
                <a href={address.mapsUrl} target="_blank" rel="noopener noreferrer" className="textlink">
                  {dict.cta.getDirections} →
                </a>
              </div>
              <div className="panel">
                <h3 style={{ marginTop: 0 }}>{dict.contact.callTitle}</h3>
                <a href={`tel:${contact.phoneE164}`}>{contact.phone}</a>
              </div>
              <div className="panel">
                <h3 style={{ marginTop: 0 }}>{dict.contact.emailTitle}</h3>
                <a href={`mailto:${contact.infoEmail}`}>{contact.infoEmail}</a>
                <br />
                <a href={contact.instagramUrl} target="_blank" rel="noopener noreferrer">
                  Instagram @{contact.instagram}
                </a>
              </div>
            </div>
          </div>
        </div>
      </section>
    </>
  );
}
