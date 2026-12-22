"use client";

import { useEffect, useState } from "react";
import Script from "next/script";

/**
 * Analytics (plan §62): GA4 + Meta Pixel load ONLY after cookie consent.
 * Reads `sm_consent` on mount and listens for the `sm-consent` event so the
 * scripts mount the moment the visitor accepts — no reload needed.
 */
export default function Analytics() {
  const [granted, setGranted] = useState(false);
  const ga4 = process.env.NEXT_PUBLIC_GA4_ID;
  const pixel = process.env.NEXT_PUBLIC_META_PIXEL_ID;

  useEffect(() => {
    const has = document.cookie.split("; ").some((c) => c.startsWith("sm_consent=granted"));
    setGranted(has);
    const onConsent = (e: Event) => {
      const detail = (e as CustomEvent<{ granted: boolean }>).detail;
      setGranted(Boolean(detail?.granted));
    };
    window.addEventListener("sm-consent", onConsent);
    return () => window.removeEventListener("sm-consent", onConsent);
  }, []);

  if (!granted) return null;

  return (
    <>
      {ga4 ? (
        <>
          <Script
            src={`https://www.googletagmanager.com/gtag/js?id=${ga4}`}
            strategy="afterInteractive"
          />
          <Script id="ga4-init" strategy="afterInteractive">
            {`window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}gtag('js',new Date());gtag('config','${ga4}',{anonymize_ip:true});`}
          </Script>
        </>
      ) : null}
      {pixel ? (
        <Script id="meta-pixel" strategy="afterInteractive">
          {`!function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)};if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}(window,document,'script','https://connect.facebook.net/en_US/fbevents.js');fbq('init','${pixel}');fbq('track','PageView');`}
        </Script>
      ) : null}
    </>
  );
}

/** Fire a consent-gated analytics event (Maps, call, IG DM, menu view, etc.). */
export function trackEvent(name: string, params?: Record<string, unknown>) {
  if (typeof window === "undefined") return;
  const w = window as unknown as {
    gtag?: (...a: unknown[]) => void;
    fbq?: (...a: unknown[]) => void;
  };
  w.gtag?.("event", name, params);
  w.fbq?.("trackCustom", name, params);
}
