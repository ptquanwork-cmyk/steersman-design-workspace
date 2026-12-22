"use client";

import { useEffect, useState } from "react";
import { getOpenStatus } from "@/lib/content/site";
import { pick, type Locale } from "@/i18n/config";

/**
 * Live "open now / closed" pill (computed client-side in Asia/Ho_Chi_Minh time
 * so it stays correct on statically rendered pages).
 */
export default function OpenStatus({
  locale,
  labels,
}: {
  locale: Locale;
  labels: { open: string; closed: string };
}) {
  const [state, setState] = useState<{ open: boolean; until?: string } | null>(null);

  useEffect(() => {
    const { open, today } = getOpenStatus();
    setState({ open, until: today && !today.closed ? today.close : undefined });
  }, []);

  if (!state) return null;

  return (
    <span className="status-pill" data-open={state.open}>
      <span className="dot" aria-hidden="true" />
      {state.open ? labels.open : labels.closed}
      {state.open && state.until ? ` · ${state.until}` : ""}
    </span>
  );
}
