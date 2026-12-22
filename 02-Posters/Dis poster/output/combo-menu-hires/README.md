# Steersman Combo Menu — high-resolution layout

## Deliverables
- A5 PNG: 3496 × 4961 px, approximately 600 dpi at 148 × 210 mm.
- A5 PDF: exact page size 148 × 210 mm; embedded original Bricolage Grotesque and Commissioner fonts, original SVG brand logotype, vector rules/frame/text.
- Post PNG: 2160 × 2160 px.
- Story PNG: 2160 × 3840 px.
- 12 separate source assets: four combos at 1448 × 1086 px, eight snacks at 1254 × 1254 px. These are original native generated sizes, not artificially enlarged. Backgrounds are white RGB, not transparent PNG.

## What changed
The menu is typeset afresh with actual font files. It is not an enlargement of the earlier low-resolution menu raster. Individual food assets are placed directly at full source resolution. Text, prices, logo and geometric elements are vector in the PDF. White photo backgrounds use Multiply blending on the cream paper background; underlying photos have not been regenerated or pixel-edited during layout.

For A5, the combo photo display area is about 49 × 37 mm, so its 1448 × 1086 px source provides over 700 ppi. Snack sources have still more resolution relative to their small displayed size. The PNG itself is raster and will eventually show pixels at extreme zoom; use the PDF for crisp text/logo at arbitrary zoom.

## Verification
All four prices, Chicken Nuggets name, eight snacks and promotion were checked from PDF text extraction. Full-page render previews were inspected. The square header overlap and Story footer spacing were corrected. Output dimensions checked after final render.

## Limits
Glass graphics are baked into previously generated photographs and still cannot be certified as exact copies of the original printed artwork. The high-resolution layout does not repair any remaining artwork differences inside these photographs. A separate exact glass artwork file has not been provided. No 4K/8K native product-photo detail is claimed.

No image generation was performed for this final typesetting pass. The available imagegen tool did not expose a model selector for the user's requested GPT 2.5 Sunburst; it was not used or claimed. Earlier asset prompts are in ../combo-assets-v2/generation-prompts.json.

A5 is trim-size without bleed or CMYK conversion. Use actual size when printing. Production source: ../build_combo_hires.py.

