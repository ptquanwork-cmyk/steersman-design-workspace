# Country BBQ × Steersman — A4 revision v5

## This revision

- Enlarged the two original Country BBQ platter photos and brought them inward to create a fuller, connected lower composition.
- Reduced rotation from 15° / −16° to 10° / −10°; more of each original tray is visible.
- Preserved bottle positions and size, logos, upper layout, wording and 129,000₫ per bottle price.
- Kairos Pro Bold is used for display headlines and the three product names. SVN-Gotham Book / Bold is used for supporting information and pricing.
- Text paths are now uniformly scaled when fitting; their native glyph proportions are preserved, without horizontal compression. Product-name font size is consistently 58 px before any uniform fitting.
- Supplied Country BBQ logo and Steersman wordmark remain the original images, not retyped/recreated.

## Print specification and limitations

PDF trim: 210 × 297 mm; 3 mm bleed each side; media 216 × 303 mm. Print Actual size / 100%. Artwork is RGB/sRGB and text is outlined vector. No font software is embedded. Country BBQ must confirm its licensed Kairos/Gotham usage before commercial printing.

Both brand font families lack U+20AB; the price's ₫ symbol alone is outlined from Commissioner Bold. All other poster typography is generated from the verified brand font files.

The published menu photos are 600 × 600 px. Larger placement gives approximately 128–136 effective DPI; the exported canvas is 300 DPI but cannot create genuine missing photographic detail. Larger original photography is needed for native 300-DPI food images. Food itself was not generated or reconstructed with AI. Bottle retouches are unchanged from v4.

## Source photography

- https://pcuisine.com/wp-content/uploads/2026/01/04.-Family-Platter-1700gr.webp
- https://pcuisine.com/wp-content/uploads/2026/01/03.-Austin-Platter-1200gr.webp

All photo pixels are from these published original images, clipped and positioned non-destructively in SVG. Prior versions remain unchanged.

## Rebuild

Run `revise_country_brand.py --fuller-food`, then `render_country_brand.js Country-BBQ-x-Steersman_A4-brand-v5`, then `export_country_brand_pdf.py Country-BBQ-x-Steersman_A4-brand-v5` from the workspace root with the bundled runtimes.

The final PDF was rendered and visually inspected. Bleed and trim dimensions were checked. All SVG image assets are embedded and all typography is outlined.
