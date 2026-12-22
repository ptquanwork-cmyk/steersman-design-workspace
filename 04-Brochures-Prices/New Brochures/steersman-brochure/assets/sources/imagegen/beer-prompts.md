# Craft Beer image-generation prompts

Mode: Codex built-in Image Gen, one edit call per product.

Referenced images for every call:

1. The named product PNG in `Package to understand Steerman/Products/Craft Beer/` (edit target and silhouette).
2. `Package to understand Steerman/Beer.png` (front-label authority).
3. `Package to understand Steerman/New Logo and Font/Logo/Logomark/PNG/3.Logomark_Anchor.png` (exact new logo insert).

Prompt template used verbatim with the values below substituted:

```text
Use case: precise-object-edit / compositing
Asset type: high-resolution portrait product cutout for a premium web and Word brochure.
Input images: Image 1 is the edit target and exact bottle silhouette; Image 2 is the authoritative {product} front-label reference; Image 3 is the exact new STEERSMAN logomark insert.
Primary request: Produce one straight-on, centered, full-height 330 ml amber glass bottle of STEERSMAN {product} {style}. Preserve Image 1 bottle geometry and all label artwork exactly. Replace only the old circular brewery emblem at the top of the label with the exact new logomark from Image 3, in dark Anchor ink, maintaining the same placement and natural label perspective. Improve only material realism, edge definition, print sharpness, and clean studio highlights.
Text that must remain verbatim and fully legible: "{product}", "{style}", "{abv}", "330 ml".
Scene/backdrop: perfectly flat solid {key} chroma-key background, uniform corner to corner, with no gradient, texture, floor plane, reflection, cast shadow, or contact shadow.
Composition: entire bottle visible, perfectly upright, front-facing, centered, generous padding on all sides, portrait crop.
Constraints: lock label {palette}, {illustration} illustration, typography, white trim, bottle cap, amber-glass silhouette, text, spelling, ABV, and volume; change only the old emblem and the studio polish. No new decorations, no extra copy, no watermark. Do not use {key} on the bottle or label.
```

| product | style | abv | key | palette | illustration |
| --- | --- | --- | --- | --- | --- |
| FLYING BEES | Brewed with Premium Honey | 4.9% | #00FF00 | yellow palette | sailor/bee/honey |
| DARK HORSE | Brown Ale | 5.5% | #00FF00 | orange palette | sailor/horse |
| HOPPY MONSTER | Session Ale | 6.0% | #FF00FF | green palette | sailor/monster/barrel/hops |
| SPACE PIRATE | Galaxy Hopped Lager | 4.2% | #00FF00 | purple palette | pirate/parrot/hops |
