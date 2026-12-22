import localFont from "next/font/local";
import { Geist } from "next/font/google";

/** Bronco — display face for headings, nav and CTAs (plan §8). */
export const bronco = localFont({
  src: "../../public/fonts/Bronco.ttf",
  variable: "--font-display",
  display: "swap",
  weight: "400",
});

/** Geist Sans — long-form body copy (plan §8). */
export const geist = Geist({
  // latin-ext covers Vietnamese diacritics.
  subsets: ["latin", "latin-ext"],
  variable: "--font-body",
  display: "swap",
});
