"use client";

import Image from "next/image";
import { useEffect, useRef, useState, type CSSProperties } from "react";

const AGE_COOKIE = "sm_age_ok";

// Real taproom + brewery photos, cycled behind the hero.
const HERO_PHOTOS = [
  "/photos/hero-1.jpg",
  "/photos/hero-2.jpg",
  "/photos/hero-3.jpg",
  "/photos/hero-4.jpg",
  "/photos/hero-5.jpg",
];

function ageConfirmed(): boolean {
  return document.cookie.split("; ").some((cookie) => cookie.startsWith(`${AGE_COOKIE}=1`));
}

export default function HeroReveal({ images }: { images: string[] }) {
  const [active, setActive] = useState(false);
  const [slide, setSlide] = useState(0);
  const rootRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (ageConfirmed()) {
      setActive(true);
      return;
    }
    const reveal = () => setActive(true);
    window.addEventListener("sm-age-confirmed", reveal, { once: true });
    return () => window.removeEventListener("sm-age-confirmed", reveal);
  }, []);

  // Cross-fade through the photo set (paused for reduced-motion users).
  useEffect(() => {
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    const id = window.setInterval(() => {
      setSlide((s) => (s + 1) % HERO_PHOTOS.length);
    }, 5500);
    return () => window.clearInterval(id);
  }, []);

  useEffect(() => {
    const root = rootRef.current;
    if (!root || window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    const onPointerMove = (event: PointerEvent) => {
      const rect = root.getBoundingClientRect();
      const x = (event.clientX - rect.left) / rect.width - 0.5;
      const y = (event.clientY - rect.top) / rect.height - 0.5;
      root.style.setProperty("--hero-shift-x", `${x * 18}px`);
      root.style.setProperty("--hero-shift-y", `${y * 12}px`);
    };
    const reset = () => {
      root.style.setProperty("--hero-shift-x", "0px");
      root.style.setProperty("--hero-shift-y", "0px");
    };
    root.addEventListener("pointermove", onPointerMove, { passive: true });
    root.addEventListener("pointerleave", reset);
    return () => {
      root.removeEventListener("pointermove", onPointerMove);
      root.removeEventListener("pointerleave", reset);
    };
  }, []);

  return (
    <div className="hero__visual" ref={rootRef}>
      <div className="hero__slides" aria-hidden="true">
        {HERO_PHOTOS.map((src, index) => (
          <Image
            key={src}
            src={src}
            alt=""
            fill
            priority={index === 0}
            quality={82}
            sizes="100vw"
            className="hero__slide"
            data-active={index === slide}
          />
        ))}
      </div>
      <div className="hero__photo-mask" aria-hidden="true" />
      <div className="hero__products" data-active={active} aria-hidden="true">
        {images.map((src, index) => (
          <span
            className="hero__product"
            key={src}
            style={{ "--product-index": index } as CSSProperties}
          >
            <Image src={src} alt="" width={320} height={452} priority={index < 4} />
          </span>
        ))}
      </div>
    </div>
  );
}
