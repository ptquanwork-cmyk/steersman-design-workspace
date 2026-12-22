# Country BBQ × Steersman — A4 brand revision v4

## Deliverables

- PDF: `pdf/Country-BBQ-x-Steersman_A4-brand-v4-print.pdf`
- Trimmed PNG: `preview/Country-BBQ-x-Steersman_A4-brand-v4-preview.png`
- Bleed PNG: `Country-BBQ-x-Steersman_A4-brand-v4-bleed.png`
- Self-contained SVG: `Country-BBQ-x-Steersman_A4-brand-v4-source.svg`
- Asset provenance: `Country-BBQ-x-Steersman_A4-brand-v4-asset-notes.json`

Trim is 210 × 297 mm. Media/bleed is 216 × 303 mm, with 3 mm bleed on each edge. Print at Actual size / 100%; use the PDF TrimBox for finishing. Original approved files are preserved separately.

## Design implementation

Approved headline, copy, logos, bottle positions, price and basic page geometry were preserved. The supplied Country BBQ palette is used for designed shapes and type: Texas Orange #CB6015, Charcoal #211C19, Warm Ivory #F5EBDD, with #6B321A / #D2B38A / #E69A5E accents. Photography and existing logos/beer labels retain their original colors.

Actual downloaded Kairos Pro Bold and SVN-Gotham Book / Bold were verified using internal font metadata. All poster typography is outlined in SVG and PDF, so no substitution occurs when opening them. Neither font contains U+20AB; only the ₫ symbol uses an outlined Commissioner Bold glyph. No font software is embedded in delivered artwork. Downloads do not establish a commercial license: Country BBQ must confirm its licensed Kairos/Gotham usage before commercial production. Fonts have not been installed system-wide.

Font sources:

- https://exfont.com/kairos-pro-bold.font
- https://hyra.network/id/media-kit
- https://www.myfonts.com/collections/kairos-font-monotype-imaging/

## Real Country BBQ dishes

Replaced synthetic food with clean Family and Austin platter images from the restaurant's published menu, using native non-destructive SVG clipping and rotation. Food was not generated, reconstructed or enhanced with AI.

- https://pcuisine.com/country-bbq-menu/
- https://pcuisine.com/wp-content/uploads/2026/01/04.-Family-Platter-1700gr.webp
- https://pcuisine.com/wp-content/uploads/2026/01/03.-Austin-Platter-1200gr.webp

Both full menu images are 600 × 600 px. Effective placed resolution is about 158–167 DPI. The print canvas is 300 DPI and typography is vector, but upscaling cannot recover missing food-photo detail. Larger originals from Country BBQ would be required for native 300-DPI food photography. WebP originals were losslessly decoded to PNG for SVG renderer compatibility.

## Bottle retouch — imagegen edit mode

Input assets: `assets/flying-bees.png`, `assets/hoppy-monster.png`, `assets/dark-horse.png`. These are the supplied/reference bottle graphics, not newly photographed products. AI-assisted edits improve glass, lighting and material realism; they are not a claim of pixel-identical label restoration or actual photography.

Retouch direction applied independently to each bottle:

> Retouch the supplied bottle into a premium realistic studio product photograph. Preserve this exact bottle's proportions, shape, cap, label silhouette, original brand artwork, character illustrations, label colors, product name and readable information. Improve brown glass thickness, amber translucency, physically plausible specular reflections, restrained condensation, and realistic matte paper. Use a soft studio key light from the upper left and a subtle warm rim from the right. Keep the entire bottle visible and centered, with a transparent background. No new branding, no props, no shadows baked into the transparent background, and no invented product information.

Dark Horse correction direction:

> Change only the incorrectly retouched ABV on the Dark Horse label to the original 5.5%. Preserve the bottle, label illustration, product name, other text, lighting, materials and transparent background. Do not alter anything else.

The corrected Dark Horse asset is `assets/dark-horse-retouched-v4.png`; its intermediate draft is not used in any deliverable. Flying Bees original 4.9% and Dark Horse original 5.5% were visually checked. Main product names and label identities were inspected against originals.

## Verification

- PDF rendered with Poppler and visually checked after the final food replacement.
- One page; MediaBox/BleedBox 216 × 303 mm, TrimBox 210 × 297 mm inset 3 mm.
- Bleed PNG: 2551 × 3579 px, 300 DPI. Trimmed PNG: 2481 × 3509 px, 300 DPI.
- Correct product order and common price 129,000₫ per bottle.
- Country BBQ supplied logo and Steersman wordmark retained.
- SVG embeds assets and outlines type; no external asset/font dependencies.
- PDF contains raster photo/design base and vector outlined type; no editable text or embedded font files.
- RGB/sRGB artwork; no printer-specific CMYK profile was supplied. Request a printed color proof and conversion using the printer's profile before a large production run.

Rebuild from workspace root: `revise_country_brand.py`, then `render_country_brand.js`, then `export_country_brand_pdf.py`. Python requires reportlab, pypdf and fontTools in `tmp/font-tools`; Node uses bundled sharp.
