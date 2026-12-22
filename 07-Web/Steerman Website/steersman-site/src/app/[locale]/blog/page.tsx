import Link from "next/link";
import type { Metadata } from "next";
import { isLocale, pick, type Locale } from "@/i18n/config";
import { getDictionary } from "@/i18n/dictionaries";
import { pageMetadata } from "@/lib/seo";
import { sortedPosts } from "@/lib/content/posts";
import { formatDate } from "@/lib/format";
import PageHero from "@/components/PageHero";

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
    path: "/blog",
    title: dict.blog.title,
    description: dict.blog.intro,
  });
}

export default async function BlogPage({ params }: { params: Promise<{ locale: string }> }) {
  const { locale: raw } = await params;
  const locale: Locale = isLocale(raw) ? raw : "en";
  const dict = getDictionary(locale);
  const posts = sortedPosts();

  return (
    <>
      <PageHero kicker={dict.sections.journal} title={dict.blog.title} intro={dict.blog.intro} />
      <section>
        <div className="shell">
          {posts.length > 0 ? (
            <div className="card-grid grid-2">
              {posts.map((post) => (
                <article className="panel" key={post.slug}>
                  <p className="kicker">{formatDate(post.publishedAt, locale)}</p>
                  <h3>
                    <Link href={`/${locale}/blog/${post.slug}`}>{pick(post.title, locale)}</Link>
                  </h3>
                  <p>{pick(post.excerpt, locale)}</p>
                  <Link href={`/${locale}/blog/${post.slug}`} className="textlink">
                    {dict.cta.readMore} →
                  </Link>
                </article>
              ))}
            </div>
          ) : (
            <p className="lede muted">{dict.blog.none}</p>
          )}
        </div>
      </section>
    </>
  );
}
