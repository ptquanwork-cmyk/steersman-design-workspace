"use client";

import { useState, useRef, type FormEvent } from "react";
import Script from "next/script";
import type { Dictionary } from "@/i18n/dictionaries";
import type { Locale } from "@/i18n/config";
import type { LeadType } from "@/lib/leads";
import { trackEvent } from "./Analytics";

type Status = "idle" | "sending" | "success" | "error";

function Label({
  htmlFor,
  children,
  required,
  optional,
  dict,
}: {
  htmlFor: string;
  children: React.ReactNode;
  required?: boolean;
  optional?: boolean;
  dict: Dictionary;
}) {
  return (
    <label htmlFor={htmlFor}>
      {children}
      {required && <span className="req" aria-hidden="true"> *</span>}
      {optional && <span className="opt"> ({dict.form.optional})</span>}
    </label>
  );
}

export default function LeadForm({
  variant,
  dict,
  locale,
}: {
  variant: LeadType;
  dict: Dictionary;
  locale: Locale;
}) {
  const [status, setStatus] = useState<Status>("idle");
  const [message, setMessage] = useState<string>("");
  const formRef = useRef<HTMLFormElement>(null);
  const f = dict.form;
  const turnstileKey = process.env.NEXT_PUBLIC_TURNSTILE_SITE_KEY;

  async function onSubmit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const form = e.currentTarget;
    const fd = new FormData(form);
    const payload: Record<string, unknown> = { type: variant, locale };
    fd.forEach((value, key) => {
      if (key === "consent") payload[key] = value === "on" || value === "true";
      else payload[key] = value;
    });
    // Turnstile token, if present.
    const token = fd.get("cf-turnstile-response");
    if (token) payload.token = token;

    setStatus("sending");
    setMessage("");
    try {
      const res = await fetch("/api/leads", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = (await res.json()) as { ok: boolean; error?: string };
      if (res.ok && data.ok) {
        setStatus("success");
        setMessage(f.success);
        form.reset();
        trackEvent(`lead_${variant}_submit`, { locale });
      } else if (data.error === "validation") {
        setStatus("error");
        setMessage(f.missingFields);
      } else {
        setStatus("error");
        setMessage(f.error);
      }
    } catch {
      setStatus("error");
      setMessage(f.error);
    }
  }

  return (
    <form ref={formRef} className="lead-form" onSubmit={onSubmit} noValidate>
      {/* Honeypot — leave empty; bots fill it (plan §55). */}
      <div className="hp-field" aria-hidden="true">
        <label htmlFor={`cw-${variant}`}>Company website</label>
        <input id={`cw-${variant}`} type="text" name="company_website" tabIndex={-1} autoComplete="off" />
      </div>

      {variant === "wholesale" && (
        <>
          <div className="field-row">
            <div className="field">
              <Label htmlFor="businessName" required dict={dict}>
                {f.businessName}
              </Label>
              <input id="businessName" name="businessName" required autoComplete="organization" />
            </div>
            <div className="field">
              <Label htmlFor="contactName" required dict={dict}>
                {f.contactName}
              </Label>
              <input id="contactName" name="contactName" required autoComplete="name" />
            </div>
          </div>
          <div className="field-row">
            <div className="field">
              <Label htmlFor="email" required dict={dict}>
                {f.email}
              </Label>
              <input id="email" name="email" type="email" required autoComplete="email" />
            </div>
            <div className="field">
              <Label htmlFor="phone" optional dict={dict}>
                {f.phone}
              </Label>
              <input id="phone" name="phone" type="tel" autoComplete="tel" />
            </div>
          </div>
          <div className="field">
            <Label htmlFor="location" required dict={dict}>
              {f.location}
            </Label>
            <input id="location" name="location" required />
          </div>
          <div className="field-row">
            <div className="field">
              <Label htmlFor="products" optional dict={dict}>
                {f.productsInterested}
              </Label>
              <input id="products" name="products" placeholder="Flying Bees, Mango…" />
            </div>
            <div className="field">
              <Label htmlFor="estimatedVolume" optional dict={dict}>
                {f.estimatedVolume}
              </Label>
              <input id="estimatedVolume" name="estimatedVolume" placeholder="e.g. 2 kegs / week" />
            </div>
          </div>
          <div className="field">
            <Label htmlFor="notes" optional dict={dict}>
              {f.notes}
            </Label>
            <textarea id="notes" name="notes" />
          </div>
        </>
      )}

      {variant === "contact" && (
        <>
          <div className="field-row">
            <div className="field">
              <Label htmlFor="name" required dict={dict}>
                {f.name}
              </Label>
              <input id="name" name="name" required autoComplete="name" />
            </div>
            <div className="field">
              <Label htmlFor="email" required dict={dict}>
                {f.email}
              </Label>
              <input id="email" name="email" type="email" required autoComplete="email" />
            </div>
          </div>
          <div className="field">
            <Label htmlFor="subject" required dict={dict}>
              {f.subject}
            </Label>
            <input id="subject" name="subject" required />
          </div>
          <div className="field">
            <Label htmlFor="message" required dict={dict}>
              {f.message}
            </Label>
            <textarea id="message" name="message" required />
          </div>
        </>
      )}

      {variant === "club" && (
        <>
          <div className="field">
            <Label htmlFor="name" required dict={dict}>
              {f.name}
            </Label>
            <input id="name" name="name" required autoComplete="name" />
          </div>
          <div className="field-row">
            <div className="field">
              <Label htmlFor="email" dict={dict} optional>
                {f.email}
              </Label>
              <input id="email" name="email" type="email" autoComplete="email" />
            </div>
            <div className="field">
              <Label htmlFor="phone" dict={dict} optional>
                {f.phone}
              </Label>
              <input id="phone" name="phone" type="tel" autoComplete="tel" />
            </div>
          </div>
          <div className="field">
            <Label htmlFor="city" dict={dict} optional>
              {f.city}
            </Label>
            <input id="city" name="city" autoComplete="address-level2" />
          </div>
          <label className="checkbox">
            <input type="checkbox" name="consent" required />
            <span>{f.clubConsent}</span>
          </label>
        </>
      )}

      {turnstileKey && (
        <>
          <Script src="https://challenges.cloudflare.com/turnstile/v0/api.js" strategy="lazyOnload" />
          <div className="cf-turnstile" data-sitekey={turnstileKey} />
        </>
      )}

      {status !== "idle" && status !== "sending" && message && (
        <p className="form-status" data-kind={status === "success" ? "success" : "error"} role="status">
          {message}
        </p>
      )}

      <button type="submit" className="btn btn--primary" disabled={status === "sending"}>
        {status === "sending" ? dict.cta.sending : dict.cta.submit}
      </button>
    </form>
  );
}
