"use client";

import { useEffect } from "react";
import { trackEvent } from "./Analytics";

/** Fires a consent-gated `menu_view` event on mount (plan §62). */
export default function MenuViewTracker() {
  useEffect(() => {
    trackEvent("menu_view");
  }, []);
  return null;
}
