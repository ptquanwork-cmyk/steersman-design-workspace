import { describe, it, expect } from "vitest";
import { validateLead, isHoneypotTripped } from "@/lib/leads";

/** Plan §55, §68: form validation + honeypot. */

describe("wholesale validation", () => {
  it("accepts a complete wholesale lead", () => {
    const r = validateLead({
      type: "wholesale",
      businessName: "Midway",
      contactName: "Anh Tu",
      email: "tu@midway.vn",
      location: "District 1",
    });
    expect(r.ok).toBe(true);
    expect(r.lead?.type).toBe("wholesale");
  });

  it("rejects missing required fields", () => {
    const r = validateLead({ type: "wholesale", businessName: "Midway" });
    expect(r.ok).toBe(false);
    expect(r.errors).toContain("contactName");
    expect(r.errors).toContain("email");
    expect(r.errors).toContain("location");
  });
});

describe("contact validation", () => {
  it("accepts a complete contact lead", () => {
    const r = validateLead({
      type: "contact",
      name: "Mai",
      email: "mai@example.com",
      subject: "Hello",
      message: "Great beer!",
    });
    expect(r.ok).toBe(true);
  });

  it("rejects an invalid email", () => {
    const r = validateLead({
      type: "contact",
      name: "Mai",
      email: "not-an-email",
      subject: "Hi",
      message: "x",
    });
    expect(r.ok).toBe(false);
    expect(r.errors).toContain("email");
  });
});

describe("club validation", () => {
  it("requires consent and at least one contact channel", () => {
    const noConsent = validateLead({ type: "club", name: "Linh", email: "l@x.com", consent: false });
    expect(noConsent.ok).toBe(false);
    expect(noConsent.errors).toContain("consent");

    const noChannel = validateLead({ type: "club", name: "Linh", consent: true });
    expect(noChannel.ok).toBe(false);
    expect(noChannel.errors).toContain("contact");
  });

  it("accepts a phone-only signup with consent", () => {
    const r = validateLead({ type: "club", name: "Linh", phone: "0900000000", consent: true });
    expect(r.ok).toBe(true);
  });
});

describe("honeypot", () => {
  it("detects a filled honeypot field", () => {
    expect(isHoneypotTripped({ company_website: "http://spam" })).toBe(true);
    expect(isHoneypotTripped({ company_website: "" })).toBe(false);
    expect(isHoneypotTripped({})).toBe(false);
  });
});

describe("unknown lead type", () => {
  it("is rejected", () => {
    expect(validateLead({ type: "spam" }).ok).toBe(false);
  });
});
