import Link from "next/link";

export default function NotFound() {
  return (
    <section className="page-hero tone-ink" style={{ minHeight: "60vh", display: "flex", alignItems: "center" }}>
      <div className="shell center">
        <p className="display" style={{ fontSize: "clamp(4rem,16vw,9rem)", color: "var(--yellow)" }}>
          404
        </p>
        <p className="lede" style={{ margin: "0 auto 1.5rem" }}>
          This page drifted off course.
        </p>
        <Link href="/en" className="btn btn--primary">
          Back to home
        </Link>
      </div>
    </section>
  );
}
