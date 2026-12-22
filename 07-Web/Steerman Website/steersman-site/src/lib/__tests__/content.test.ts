import { describe, it, expect } from "vitest";
import { pick } from "@/i18n/config";
import { drinks, drinksByCategory, fleetDrinks } from "@/lib/content/drinks";
import { promotions, getActivePromotion } from "@/lib/content/promotions";
import { upcomingEvents, pastEvents } from "@/lib/content/events";

/** Plan §68: minimal automated tests. */

describe("locale fallback", () => {
  it("returns the Vietnamese value when present", () => {
    expect(pick({ en: "Hello", vi: "Xin chào" }, "vi")).toBe("Xin chào");
  });

  it("falls back to English when Vietnamese is missing or empty", () => {
    expect(pick({ en: "Hello" }, "vi")).toBe("Hello");
    expect(pick({ en: "Hello", vi: "" }, "vi")).toBe("Hello");
    expect(pick({ en: "Hello", vi: "   " }, "vi")).toBe("Hello");
  });

  it("always returns English for the en locale", () => {
    expect(pick({ en: "Hello", vi: "Xin chào" }, "en")).toBe("Hello");
  });
});

describe("promotion expiry", () => {
  it("hides a promotion before its start window", () => {
    const before = new Date("2025-06-01T00:00:00+07:00");
    expect(getActivePromotion(before)).toBeNull();
  });

  it("shows a promotion inside its window", () => {
    const during = new Date("2026-06-30T12:00:00+07:00");
    const active = getActivePromotion(during);
    expect(active?.id).toBe("thirsty-thursday");
  });

  it("hides a promotion after its end window", () => {
    const after = new Date("2027-06-01T00:00:00+07:00");
    expect(getActivePromotion(after)).toBeNull();
  });

  it("every promotion has start before end", () => {
    for (const p of promotions) {
      expect(new Date(p.startAt).getTime()).toBeLessThan(new Date(p.endAt).getTime());
    }
  });
});

describe("event auto-archive", () => {
  it("lists BBQ & Brews Fest as upcoming before it ends", () => {
    const before = new Date("2026-07-01T00:00:00+07:00");
    expect(upcomingEvents(before).some((e) => e.slug === "bbq-brews-fest-2026")).toBe(true);
    expect(pastEvents(before).some((e) => e.slug === "bbq-brews-fest-2026")).toBe(false);
  });

  it("archives BBQ & Brews Fest after it ends", () => {
    const after = new Date("2026-07-10T00:00:00+07:00");
    expect(upcomingEvents(after).some((e) => e.slug === "bbq-brews-fest-2026")).toBe(false);
    expect(pastEvents(after).some((e) => e.slug === "bbq-brews-fest-2026")).toBe(true);
  });
});

describe("product availability & catalogue", () => {
  it("has 4 distributed craft beers and 4 distributed hard sodas", () => {
    const distributedBeers = drinksByCategory("beer").filter((d) => d.available === "distributed");
    const distributedSodas = drinksByCategory("soda").filter((d) => d.available === "distributed");
    expect(distributedBeers).toHaveLength(4);
    expect(distributedSodas).toHaveLength(4);
  });

  it("marks Easy Voyage Pilsner and Yuzu Lemon as taproom exclusive", () => {
    expect(drinks.find((d) => d.slug === "easy-voyage")?.available).toBe("taproom");
    expect(drinks.find((d) => d.slug === "yuzu-lemon")?.available).toBe("taproom");
  });

  it("keeps Hop Water as a non-alcoholic taproom-only item", () => {
    const hw = drinks.find((d) => d.slug === "hop-water");
    expect(hw?.category).toBe("water");
    expect(hw?.available).toBe("taproom");
    expect(hw?.abv).toBe(0);
  });

  it("uses 5.0% for Mango (website spec, not the legacy 4.9% packshot)", () => {
    expect(drinks.find((d) => d.slug === "mango")?.abv).toBe(5.0);
  });

  it("only flies photographed, distributed products in the hero fleet", () => {
    expect(fleetDrinks).toHaveLength(8);
    expect(fleetDrinks.every((d) => d.image && d.available === "distributed")).toBe(true);
  });

  it("gives every fleet drink a real packshot file path", () => {
    for (const d of fleetDrinks) {
      expect(d.image).toMatch(/^\/products\/(craft-beer|hard-sodas)\/.+\.png$/);
    }
  });
});
