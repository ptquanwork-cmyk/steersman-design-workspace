"use client";

import { useEffect, useState } from "react";
import type { Dictionary } from "@/i18n/dictionaries";

const COOKIE = "sm_age_ok";

function hasConfirmed(): boolean {
  if (typeof document === "undefined") return false;
  return document.cookie.split("; ").some((c) => c.startsWith(`${COOKIE}=1`));
}

/**
 * Age gate (plan §66). First visit shows an 18+ confirmation. We only store a
 * confirmation cookie — never a date of birth. Confirming also signals the hero
 * canvas to start loading (event `sm-age-confirmed`).
 */
export default function AgeGate({ dict }: { dict: Dictionary }) {
  const [status, setStatus] = useState<"loading" | "open" | "confirmed" | "denied">(
    "loading",
  );
  const t = dict.ageGate;

  useEffect(() => {
    setStatus(hasConfirmed() ? "confirmed" : "open");
  }, []);

  useEffect(() => {
    // Lock scroll while the gate blocks the page.
    if (status === "open" || status === "denied") {
      const prev = document.body.style.overflow;
      document.body.style.overflow = "hidden";
      return () => {
        document.body.style.overflow = prev;
      };
    }
  }, [status]);

  function confirm() {
    const oneYear = 60 * 60 * 24 * 365;
    document.cookie = `${COOKIE}=1; path=/; max-age=${oneYear}; samesite=lax`;
    setStatus("confirmed");
    window.dispatchEvent(new CustomEvent("sm-age-confirmed"));
  }

  if (status === "loading" || status === "confirmed") return null;

  return (
    <div className="age-gate" role="dialog" aria-modal="true" aria-labelledby="age-gate-title">
      <div className="age-gate__card">
        {/* Logo is always used as-is, never redrawn (plan §35). */}
        {/* eslint-disable-next-line @next/next/no-img-element */}
        <img src="/logo-steersman.png" alt="Steersman Brewery" width={96} height={96} />
        {status === "open" ? (
          <>
            <h2 id="age-gate-title">{t.title}</h2>
            <p className="lede" style={{ margin: "0 auto" }}>
              {t.body}
            </p>
            <div className="age-gate__actions">
              <button type="button" className="btn btn--primary" onClick={confirm}>
                {t.confirm}
              </button>
              <button
                type="button"
                className="btn btn--ghost"
                onClick={() => setStatus("denied")}
              >
                {t.deny}
              </button>
            </div>
            <p className="age-gate__legal">{t.legalNote}</p>
          </>
        ) : (
          <>
            <h2 id="age-gate-title">{t.title}</h2>
            <p className="lede" style={{ margin: "0 auto" }}>
              {t.denied}
            </p>
          </>
        )}
      </div>
    </div>
  );
}
