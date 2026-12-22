"use client";

import Image from "next/image";
import { useMemo, useState } from "react";
import { BoothScene, type LayoutKey } from "./BoothScene";

const layouts: { id: LayoutKey; label: string; eyebrow: string; detail: string; steps: string[] }[] = [
  {
    id: "tasting",
    label: "Tasting First",
    eyebrow: "Khuyến nghị",
    detail: "Đưa trải nghiệm thử vị vào trung tâm, minigame kéo khách sang phải và check-in ở điểm kết.",
    steps: ["Mời thử vị", "Chọn crew", "Quay quà", "Check-in"],
  },
  {
    id: "game",
    label: "Game First",
    eyebrow: "Footfall cao",
    detail: "Đặt vòng quay sát mặt tiền để tạo đám đông, sau đó dẫn về quầy thử vị và sản phẩm.",
    steps: ["Quay quà", "Follow", "Thử vị", "Mua hàng"],
  },
  {
    id: "gallery",
    label: "Open Gallery",
    eyebrow: "Thoáng nhất",
    detail: "Mở trục giữa cho nhóm đông, hai standee thành cổng dẫn về backdrop và Captain.",
    steps: ["Vào tự do", "Khám phá", "Chụp ảnh", "Tasting"],
  },
];

const artworks = [
  { id: "header", no: "01", title: "Booth Header", size: "300 × 45 cm", priority: "Final PDF", kind: "header", copy: "STEERS YOUR OWN WAY" },
  { id: "backdrop", no: "02", title: "Backdrop", size: "350 × 200 cm", priority: "Final PDF", kind: "backdrop", copy: "AHOY! WELCOME ABOARD" },
  { id: "product", no: "03", title: "Standee 1 · Product", size: "80 × 200 cm", priority: "Final PDF", kind: "product", copy: "MEET THE CREW" },
  { id: "checkin", no: "04", title: "Standee 2 · Spin", size: "80 × 200 cm", priority: "Final PDF", kind: "checkin", copy: "SPIN THE WHEEL · WIN THE GOODS!" },
  { id: "cutout", no: "05", title: "Decal Standee", size: "150 × 150 cm", priority: "Final PDF", kind: "cutout", copy: "GRAB A PINT, MATEY!" },
  { id: "tablecloth", no: "06", title: "Table Cloth Front Hang", size: "200 × 80 cm", priority: "Final PDF", kind: "tablecloth", copy: "STEERSMAN BREWERY" },
  { id: "wheel", no: "07", title: "Prize Wheel", size: "100 × 100 cm", priority: "Final PDF", kind: "wheel", copy: "WIN T-SHIRT · KEYCHAIN · PIN · CARD GAME" },
];

const labelSet = [
  { src: "/labels/label-1.webp", title: "Tropical Punch", meta: "6.5% ABV · 330 ml" },
  { src: "/labels/label-2.webp", title: "Pink Guava", meta: "4.5% ABV · 330 ml" },
  { src: "/labels/label-3.webp", title: "Mango", meta: "4.5% ABV · 330 ml" },
  { src: "/labels/label-4.webp", title: "Peach", meta: "5.0% ABV · 330 ml" },
];

const prizes = [
  { name: "Keychain", odds: "Common", weight: 32, icon: "⚓" },
  { name: "Pin", odds: "Common", weight: 30, icon: "✦" },
  { name: "Bộ cardgame", odds: "Medium rare", weight: 12, icon: "▣" },
  { name: "Áo Steersman", odds: "Legendary", weight: 4, icon: "♜" },
  { name: "Ly Steersman", odds: "Legendary", weight: 4, icon: "♨" },
  { name: "Sticker pack", odds: "Common", weight: 18, icon: "★" },
];

const generatedArtwork: Record<string, string> = {
  header: "/artwork/01-booth-header.webp",
  backdrop: "/artwork/02-main-backdrop.webp",
  product: "/artwork/03-product-standee.webp",
  checkin: "/artwork/04-checkin-standee.webp",
  cutout: "/artwork/05-captain-cutout.webp",
  tablecloth: "/artwork/06-tablecloth-front.webp",
  wheel: "/artwork/07-wheel-face.webp",
};

function Artwork({ kind, compact = false }: { kind: string; compact?: boolean }) {
  const generated = generatedArtwork[kind];
  if (generated) {
    return (
      <div className={`art generated-art generated-${kind} ${compact ? "is-compact" : ""}`}>
        <Image src={generated} alt={`${kind} generated campaign artwork`} fill unoptimized sizes="(max-width: 700px) 100vw, 720px" />
      </div>
    );
  }
  if (kind === "cutout") {
    return (
      <div className="art cutout-art">
        <Image src="/icons/captain.png" alt="Captain character cutout" fill unoptimized sizes="(max-width: 700px) 100vw, 420px" />
        <span>GRAB A PINT, MATEY!</span>
      </div>
    );
  }
  if (kind === "tablecloth") {
    return (
      <div className="art tablecloth-art">
        <img src="/brand/logo-horizon.webp" alt="Steersman logo" />
        <strong>STEER YOUR OWN WAY</strong>
        <i>〰 〰 〰 〰 〰</i>
      </div>
    );
  }
  if (kind === "product") {
    return (
      <div className="art product-art">
        <div><small>MEET THE</small><strong>CREW</strong><em>CRAFT BEER + HARD SODA</em></div>
        <img src="/products/Flying Bees.webp" alt="Flying Bees product" />
        <img src="/products/Tropical Punch.webp" alt="Tropical Punch product" />
      </div>
    );
  }
  if (kind === "checkin") {
    return (
      <div className="art checkin-art">
        <img src="/brand/logo-canvas.webp" alt="Steersman logo" />
        <small>FOLLOW · SPIN · WIN</small>
        <strong>SPIN THE<br />WHEEL</strong>
        <div className="mini-wheel" aria-hidden="true" />
        <span className="qr-box">QR</span>
        <em>@steersmanbrewery</em>
      </div>
    );
  }
  if (kind === "header") {
    return (
      <div className="art header-art">
        <img src="/brand/logo-horizon.webp" alt="Steersman logo" />
        <strong>STEER YOUR OWN WAY</strong>
        <div className="wave-line">≈ ≈ ≈ ≈ ≈ ≈ ≈ ≈</div>
      </div>
    );
  }
  return (
    <div className={`art backdrop-art ${compact ? "is-compact" : ""}`}>
      <img className="backdrop-logo" src="/brand/logo-canvas.webp" alt="Steersman logo" />
      <div className="backdrop-copy"><small>AHOY!</small><strong>WELCOME<br />ABOARD</strong><em>CRAFTED FOR THE CURIOUS</em></div>
      <img className="captain" src="/icons/captain.png" alt="Steersman Captain" />
      <div className="product-line">
        <img src="/products/Flying Bees.webp" alt="Flying Bees" />
        <img src="/products/Hoppy Monster.webp" alt="Hoppy Monster" />
        <img src="/products/Tropical Punch.webp" alt="Tropical Punch" />
        <img src="/products/Mango.webp" alt="Mango" />
      </div>
    </div>
  );
}

function SpinWheel() {
  const [rotation, setRotation] = useState(0);
  const [winner, setWinner] = useState<string | null>(null);
  const [spinning, setSpinning] = useState(false);
  const spin = () => {
    if (spinning) return;
    setSpinning(true);
    setWinner(null);
    const total = prizes.reduce((sum, prize) => sum + prize.weight, 0);
    let value = Math.random() * total;
    const index = prizes.findIndex((prize) => ((value -= prize.weight) <= 0));
    const landing = index < 0 ? 0 : index;
    setRotation((current) => current + 1800 + (360 - landing * 60) + 20);
    window.setTimeout(() => {
      setWinner(prizes[landing].name);
      setSpinning(false);
    }, 3900);
  };

  return (
    <div className="game-grid">
      <div className="wheel-wrap">
        <div className="wheel-pointer" />
        <div className="wheel" style={{ transform: `rotate(${rotation}deg)` }}>
          <Image src="/artwork/07-wheel-face.webp" alt="Final Steersman prize wheel artwork" fill unoptimized sizes="430px" />
        </div>
        <button className="primary spin-button" onClick={spin} disabled={spinning}>{spinning ? "ĐANG QUAY…" : "QUAY NGAY"}</button>
        <p className={`winner ${winner ? "show" : ""}`}>{winner ? `AHOY! BẠN TRÚNG ${winner.toUpperCase()}` : "Thử xác suất giải thưởng thật"}</p>
      </div>
      <div className="prize-list">
        <div className="section-kicker">PRIZE MANIFEST</div>
        <h3>Hàng hóa trên tàu</h3>
        {prizes.slice(0, 5).map((prize) => (
          <div className="prize-row" key={prize.name}>
            <span className="prize-icon">{prize.icon}</span>
            <strong>{prize.name}</strong>
            <em className={prize.odds === "Legendary" ? "legendary" : ""}>{prize.odds}</em>
          </div>
        ))}
        <p className="fine-print">Tỉ lệ đề xuất: Keychain 32% · Pin 30% · Sticker 18% · Cardgame 12% · Áo 4% · Ly 4%.</p>
      </div>
    </div>
  );
}

export function BoothExperience() {
  const [layout, setLayout] = useState<LayoutKey>("tasting");
  const [showFlow, setShowFlow] = useState(true);
  const [selected, setSelected] = useState<string | null>(null);
  const active = useMemo(() => layouts.find((item) => item.id === layout)!, [layout]);
  const selectedArtwork = artworks.find((item) => item.id === selected);

  return (
    <main>
      <nav className="nav-shell">
        <a className="brand-lockup" href="#top" aria-label="Steersman booth home">
          <img src="/brand/logo-horizon.webp" alt="Steersman Brewery" />
          <span>LET’S NHẬU<br /><small>BOOTH EXPERIENCE</small></span>
        </a>
        <div className="nav-links">
          <a href="#booth">3D Booth</a>
          <a href="#artwork">Artwork</a>
          <a href="#game">Minigame</a>
          <a href="#specs">Production</a>
        </div>
        <a className="nav-cta" href="#booth">EXPLORE <span>↗</span></a>
      </nav>

      <header id="top" className="hero">
        <div className="hero-copy">
          <p className="eyebrow"><span>SAIGON OUTCAST</span> · 3×3 M FESTIVAL BOOTH · HEIGHT TBC</p>
          <h1>STEER<br />THE <i>PARTY.</i></h1>
          <p className="hero-lede">Một brand world nautical sống động: ghé thử vị, gặp Captain, quay hàng xịn và rời booth với một câu chuyện đáng nhớ.</p>
          <div className="hero-actions">
            <a className="primary" href="#booth">VÀO BOOTH 3D <span>↘</span></a>
            <a className="text-link" href="#artwork">XEM BỘ ARTWORK <span>→</span></a>
          </div>
          <div className="hero-stats">
            <div><b>07</b><span>booth<br />touchpoints</span></div>
            <div><b>03</b><span>layout<br />options</span></div>
            <div><b>05</b><span>prize<br />tiers</span></div>
          </div>
        </div>
        <div className="hero-art">
          <div className="sun-disc" />
          <img className="hero-captain" src="/icons/captain.png" alt="Captain Steersman holding a beer" />
          <img className="hero-beer beer-one" src="/products/Flying Bees.webp" alt="Flying Bees beer" />
          <img className="hero-beer beer-two" src="/products/Tropical Punch.webp" alt="Tropical Punch hard soda" />
          <div className="hero-stamp"><b>AHOY!</b><span>WELCOME<br />ABOARD</span></div>
          <div className="hero-wave">≈≈≈≈≈≈≈≈≈≈≈≈≈≈≈≈</div>
        </div>
      </header>

      <section id="booth" className="section booth-section">
        <div className="section-head inverse">
          <div><p className="section-kicker">01 · INTERACTIVE MODEL</p><h2>BOARD THE<br /><i>BOOTH.</i></h2></div>
          <p>Footprint booth 3×3 m; chiều cao khung đang TBC. Kéo để xoay · scroll để zoom · click trực tiếp vào fascia, backdrop, standee, Captain, quầy hoặc vòng quay để mở artwork.</p>
        </div>
        <div className="viewer-shell">
          <BoothScene layout={layout} showFlow={showFlow} onSelect={setSelected} />
          <div className="viewer-badge">LIVE 3D <span /></div>
          <div className="viewer-help">DRAG TO ORBIT · CLICK A SURFACE</div>
          <button className={`flow-toggle ${showFlow ? "active" : ""}`} onClick={() => setShowFlow((v) => !v)}><span>↝</span> CUSTOMER FLOW</button>
        </div>
        <div className="layout-panel">
          <div className="layout-tabs">
            {layouts.map((item, index) => (
              <button className={layout === item.id ? "active" : ""} onClick={() => setLayout(item.id)} key={item.id}>
                <span>0{index + 1}</span><strong>{item.label}</strong><em>{item.eyebrow}</em>
              </button>
            ))}
          </div>
          <div className="layout-detail">
            <p>{active.detail}</p>
            <div className="flow-steps">
              {active.steps.map((step, index) => <div key={step}><b>{index + 1}</b><span>{step}</span>{index < active.steps.length - 1 && <i>→</i>}</div>)}
            </div>
          </div>
        </div>
      </section>

      <section id="artwork" className="section artwork-section">
        <div className="section-head">
          <div><p className="section-kicker">02 · UNIFIED VISUAL SYSTEM</p><h2>ONE CREW.<br /><i>ONE LANGUAGE.</i></h2></div>
          <p>Bronco dẫn nhịp headline, hệ màu mới giữ nhận diện, còn sóng biển, vệt mặt trời và grain tạo một visual world xuyên suốt.</p>
        </div>
        <div className="artwork-grid">
          {artworks.map((item, index) => (
            <button className={`art-card art-card-${index + 1}`} key={item.id} onClick={() => setSelected(item.id)}>
              <div className="art-card-meta"><span>{item.no}</span><div><strong>{item.title}</strong><em>{item.size}</em></div><i>{item.priority}</i></div>
              <Artwork kind={item.kind} compact />
              <div className="art-card-open">OPEN ARTWORK <span>↗</span></div>
            </button>
          ))}
        </div>
      </section>

      <section className="section label-section">
        <div className="section-head label-head">
          <div><p className="section-kicker">03 · LATEST LABELS</p><h2>THE NEW<br /><i>SODA CREW.</i></h2></div>
          <p>Thông số lấy trực tiếp từ PDF label ngày 12 Jun 2026; bộ render cũ không được dùng làm nguồn ABV.</p>
        </div>
        <div className="label-grid">
          {labelSet.map((label, index) => (
            <article className="label-card" key={label.title}>
              <div className="label-image"><Image src={label.src} alt={`${label.title} latest can label`} fill unoptimized sizes="(max-width: 700px) 50vw, 280px" /></div>
              <span>0{index + 1}</span><h3>{label.title}</h3><p>{label.meta}</p>
            </article>
          ))}
        </div>
      </section>

      <section className="section merch-section">
        <div className="merch-visual">
          <Image src="/generated/merch-prize-world.webp" alt="AI-generated Steersman nautical prize collection with keychain, pin, glass, T-shirt and card game" fill unoptimized sizes="(max-width: 900px) 100vw, 62vw" />
          <div className="merch-brand"><img src="/brand/logo-beacon.webp" alt="Steersman Brewery" /><strong>THE CAPTAIN’S<br />PRIZE CHEST.</strong><span>GPT IMAGE GEN · OFFICIAL MARK OVERLAY</span></div>
        </div>
        <div className="merch-copy">
          <p className="section-kicker">AI-GENERATED MERCH WORLD</p>
          <h2>TAKE THE<br /><i>CREW HOME.</i></h2>
          <p>Visual merch được tạo bằng GPT Image Gen, sau đó khóa lại bằng logo mới và headline Bronco. Hệ illustration nautical dùng chung trên keychain, pin, áo, ly và bộ cardgame.</p>
          <ul><li><span>01</span> Anchor keychain · common</li><li><span>02</span> Beacon pin · common</li><li><span>03</span> Cardgame · medium rare</li><li><span>04</span> Captain tee · legendary</li><li><span>05</span> Steersman glass · legendary</li></ul>
        </div>
      </section>

      <section id="game" className="section game-section">
        <div className="section-head inverse">
          <div><p className="section-kicker">04 · SPIN-TO-WIN</p><h2>WIN THE<br /><i>GOODS.</i></h2></div>
          <p>Micro-interaction cho khách thử tại booth; tỉ lệ ưu tiên quà nhỏ, trong khi áo và ly được giữ ở mức khó trúng nhất.</p>
        </div>
        <SpinWheel />
      </section>

      <section id="specs" className="section specs-section">
        <div className="section-head">
          <div><p className="section-kicker">05 · HANDOFF</p><h2>READY THE<br /><i>SHIPYARD.</i></h2></div>
          <p>Danh mục giao thi công được map theo đúng brief; tất cả file in cần thêm bleed, profile CMYK và QR final trước khi xuất.</p>
        </div>
        <div className="spec-table">
          <div className="spec-row spec-head"><span>Deliverable</span><span>Final size</span><span>Material direction</span><span>Status</span></div>
          {[
            ["Booth footprint", "300 × 300 cm", "Khung booth hiện hữu", "Height TBC"],
            ["Booth header", "300 × 45 cm", "Theo file Real Final", "Final PDF"],
            ["Backdrop", "350 × 200 cm", "Theo file Real Final", "Final PDF"],
            ["Standee 1 · Product", "80 × 200 cm", "Theo file Real Final", "Final PDF"],
            ["Standee 2 · Spin", "80 × 200 cm", "Theo file Real Final", "Final PDF"],
            ["Decal standee", "150 × 150 cm", "Theo file Real Final", "Final PDF"],
            ["Table cloth front hang", "200 × 80 cm", "Theo file Real Final", "Final PDF"],
            ["Prize wheel", "100 × 100 cm", "Theo file Real Final", "Final PDF"],
          ].map((row) => <div className="spec-row" key={row[0]}>{row.map((cell, i) => <span key={cell} data-label={["Item", "Size", "Material", "Status"][i]}>{cell}</span>)}</div>)}
        </div>
        <div className="palette-strip">
          {["#051C2C", "#FED141", "#003C71", "#F5E1A4"].map((hex, i) => <div key={hex} style={{ background: hex, color: i === 1 || i === 3 ? "#051C2C" : "#F5E1A4" }}><strong>{["ANCHOR", "BEACON", "HORIZON", "CANVAS"][i]}</strong><span>{hex}</span></div>)}
        </div>
      </section>

      <footer>
        <img src="/brand/logo-canvas.webp" alt="Steersman Brewery" />
        <div><strong>STEER YOUR OWN WAY.</strong><span>LET’S NHẬU · SAIGON OUTCAST · BOOTH EXPERIENCE 2026</span></div>
        <a href="#top">BACK TO DECK ↑</a>
      </footer>

      {selectedArtwork && (
        <div className="modal" role="dialog" aria-modal="true" aria-label={`${selectedArtwork.title} artwork detail`} onClick={() => setSelected(null)}>
          <div className="modal-card" onClick={(event) => event.stopPropagation()}>
            <button className="modal-close" onClick={() => setSelected(null)} aria-label="Đóng">×</button>
            <div className="modal-art"><Artwork kind={selectedArtwork.kind} /></div>
            <div className="modal-info">
              <p className="section-kicker">ARTWORK {selectedArtwork.no}</p>
              <h2>{selectedArtwork.title}</h2>
              <dl><div><dt>Final size</dt><dd>{selectedArtwork.size}</dd></div><div><dt>Core copy</dt><dd>{selectedArtwork.copy}</dd></div><div><dt>Priority</dt><dd>{selectedArtwork.priority}</dd></div></dl>
              <p>Preview được render trực tiếp từ file PDF trong thư mục Real Final; cần preflight CMYK/bleed trước khi in.</p>
            </div>
          </div>
        </div>
      )}
    </main>
  );
}
