# Craft Beer Image Gen v3

Built-in Image Gen was used in edit mode, one call per product.

Shared inputs:

- Image 1: current approved product master (edit target; geometry, label, logo, name, ABV and 330 ml reference).
- Image 2: `Package to understand Steerman/Beer.png` (amber-glass material, black cap and studio-lighting reference only).

Shared prompt:

> Use case: product-mockup. Create one isolated premium beverage product cutout for the website brochure. Edit Image 1 into a convincingly photorealistic studio photograph of the same straight, upright, front-facing STEERSMAN 330 ml amber glass beer bottle. Improve only glass realism, lighting, black crown-cap realism, micro-texture and photographic finish, matching Image 2. Use a soft upper-left key light, thin cool right rim, physically plausible amber refraction and liquid depth, restrained specular streaks, subtle condensation pinpoints and tiny manufacturing imperfections. Keep the bottle vertical, centered, fully visible and geometrically consistent across the four-product set. Preserve the current circular STEERSMAN logo, label artwork, product name, ABV and 330 ml; the exact approved label will be restored deterministically afterward. Use a perfectly flat solid #00ff00 chroma-key background with no floor, shadow, gradient, texture, horizon or reflection. No props, hands, extra bottles or watermark. Do not use #00ff00 outside the label artwork.

Product invariants:

- Flying Bees Honey Ale — yellow label, 4.9% ABV, 330 ml.
- Dark Horse Brown Ale — orange label, 5.5% ABV, 330 ml.
- Hoppy Monster Session IPA — green label, 6.0% ABV, 330 ml.
- Space Pirate Lager — purple label, 4.2% ABV, 330 ml.

