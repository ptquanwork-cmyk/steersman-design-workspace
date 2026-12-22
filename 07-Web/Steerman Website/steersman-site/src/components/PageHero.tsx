export default function PageHero({
  kicker,
  title,
  intro,
  tone = "paper",
}: {
  kicker?: string;
  title: string;
  intro?: string;
  tone?: "paper" | "ink" | "yellow";
}) {
  const toneClass = tone === "ink" ? "tone-ink" : tone === "yellow" ? "tone-yellow" : "tone-paper";
  return (
    <section className={`page-hero ${toneClass}`}>
      <div className="shell">
        {kicker && <p className="kicker">{kicker}</p>}
        <h1>{title}</h1>
        {intro && <p className="lede">{intro}</p>}
      </div>
    </section>
  );
}
