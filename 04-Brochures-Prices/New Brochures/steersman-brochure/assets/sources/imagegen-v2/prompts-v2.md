# Craft Beer packshots v2

Mode: Codex built-in Image Gen, one call per SKU. Each call used the current master as edit target, `Beer.png` as the bottle/lighting reference, the matching product PNG as the authoritative artwork reference, and the official new Anchor Logomark.

Shared prompt:

> Use case: product-mockup. Create one high-end photorealistic, straight-on, upright 330 ml amber glass STEERSMAN beer bottle as a cohesive studio series matching `Beer.png`. Natural long-neck proportions, centered front label, crisp glass strip highlights, black or warm-gold crown cap as supplied, full bottle visible, no tilt or silhouette warping. Use a perfectly flat solid `#00ff00` chroma-key background with no floor, shadow, gradient, texture, reflection, extra objects or watermark. Preserve the supplied SKU label artwork, name, subtitle, ABV, 330 ml and official new STEERSMAN Logomark exactly. Avoid short/squat bottles, wide shoulders, perspective skew, condensation, colored lighting and generated replacement copy.

SKU invariants:

- Flying Bees — `FLYING BEES`, `Brewed with Premium Honey`, `4.9%`, `330 ml`, black crown cap.
- Dark Horse — `DARK HORSE`, `Brown Ale`, `5.5%`, `330 ml`, black crown cap.
- Hoppy Monster — `HOPPY MONSTER`, `Session Ale`, `6.0%`, `330 ml`, warm-gold crown cap.
- Space Pirate — `SPACE PIRATE`, `Galaxy Hopped Lager`, `4.2%`, `330 ml`, warm-gold crown cap.

Post-process: remove chroma with the installed Image Gen helper, normalize each cutout to the same 2860 px bottle height on a 2048×3072 transparent canvas, then deterministically composite the preserved approved label band (including the official new Logomark). Export 1024×1536 transparent WebP derivatives.
