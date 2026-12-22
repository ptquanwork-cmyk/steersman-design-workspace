import Link from "next/link";
import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { isLocale, pick, type Locale } from "@/i18n/config";
import { getDictionary } from "@/i18n/dictionaries";
import { pageMetadata, jsonLd, SITE_URL } from "@/lib/seo";
import { posts, getPost } from "@/lib/content/posts";
import { formatDate } from "@/lib/format";

export function generateStaticParams() {
  return posts.map((p) => ({ slug: p.slug }));
}

export async function generateMetadata({
  params,
}: {
  params: Promise<{ locale: string; slug: string }>;
}): Promise<Metadata> {
  const { locale, slug } = await params;
  const loc: Locale = isLocale(locale) ? locale : "en";
  const post = getPost(slug);
  if (!post) return {};
  return pageMetadata({
    locale: loc,
    path: `/blog/${slug}`,
    title: pick(post.title, loc) ?? "",
    description: pick(post.excerpt, loc) ?? "",
    image: post.cover,
  });
}

export default async function PostPage({
  params,
}: {
  params: Promise<{ locale: string; slug: string }>;
}) {
  const { locale: raw, slug } = await params;
  const locale: Locale = isLocale(raw) ? raw : "en";
  const dict = getDictionary(locale);
  const post = getPost(slug);
  if (!post) notFound();

  const articleLd = {
    "@context": "https://schema.org",
    "@type": "Article",
    headline: pick(post.title, locale),
    datePublished: post.publishedAt,
    author: { "@type": "Organization", name: post.author },
    publisher: { "@type": "Organization", name: "Steersman Brewery" },
    mainEntityOfPage: `${SITE_URL}/${locale}/blog/${post.slug}`,
    description: pick(post.excerpt, locale),
  };

  return (
    <>
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: jsonLd(articleLd) }} />
      <article>
        <section className="page-hero tone-ink">
          <div className="shell" style={{ maxWidth: 760 }}>
            <Link href={`/${locale}/blog`} className="textlink">
              ← {dict.blog.title}
            </Link>
            <p className="kicker" style={{ marginTop: "1rem" }}>
              {formatDate(post.publishedAt, locale)} · {post.author}
            </p>
            <h1>{pick(post.title, locale)}</h1>
            <p className="lede">{pick(post.excerpt, locale)}</p>
          </div>
        </section>
        <section>
          <div className="shell flow" style={{ maxWidth: 720 }}>
            {post.body.map((para, i) => (
              <p key={i}>{pick(para, locale)}</p>
            ))}
            <hr className="rule" style={{ margin: "2rem 0" }} />
            <Link href={`/${locale}/drinks`} className="btn btn--primary">
              {dict.cta.viewAllDrinks}
            </Link>
          </div>
        </section>
      </article>
    </>
  );
}
