# STEERSMAN Packs Visual — Prompt v1

Built-in Image Gen was used with five local references: `Beer.png`, `Can.png`, the current Mango and Peach hard-soda masters, and the approved round STEERSMAN logomark.

```text
Use case: product-mockup
Asset type: premium landscape website visualization for the STEERSMAN brochure Packs section
Primary request: Create one polished commercial product-photography scene that instantly communicates two order formats: a mixed four-pack and a 24-unit case.
Input images:
- Image 1, Beer.png: lighting, brown-glass material, bottle proportions, and the four current craft beer label color identities.
- Image 2, Can.png: aluminum material, studio realism, and group spacing only. Ignore every old label, logo, flavor detail, and printed specification in this image.
- Images 3 and 4: current hard soda packaging identity and can construction. Use one of these current designs as the single repeated SKU in the 24 case; do not mix can flavors inside the case.
- Image 5: the only approved new round STEERSMAN logomark for all carrier and case branding.
Scene/backdrop: seamless premium studio set, deep Anchor navy #051C2C transitioning softly toward warm Canvas cream #F5E1A4, restrained Beacon yellow #FED141 highlights, grounded matte navy surface, subtle realistic contact shadows, no chroma key, no transparency.
Subject and composition:
- Wide 3:2 landscape frame, editorial three-quarter camera angle, medium-low eye level.
- Foreground left-center: one sturdy premium kraft-cardboard four-bottle carrier, handle fully visible, containing exactly four assorted STEERSMAN craft beer bottles corresponding to the four Beer.png identities: Flying Bees yellow, Dark Horse orange, Hoppy Monster green, Space Pirate purple. All four distinct label colors and illustrations remain recognizable. Print the approved round logomark, exact word "STEERSMAN", and exact text "4 MIX" on the carrier.
- Background/right: one sealed 24-unit corrugated shipping case plus one open matching case. The open case clearly shows exactly 24 identical current STEERSMAN hard soda cans arranged as a tidy 6 columns by 4 rows grid, viewed from above at an angle. Print the approved round logomark, exact word "STEERSMAN", and exact text "24 CASE" on both cases.
- Keep all three packaging objects clearly separated and readable in one coherent frame; the four-pack is the hero and the two 24 cases support it.
Style/medium: high-end photorealistic beverage packaging photography, crisp commercial retouching, believable cardboard fibers, amber bottle glass, aluminum rims, subtle condensation only on products, premium shelf-impact art direction.
Lighting/mood: bright controlled softbox key from upper left, narrow cool rim light, warm bounce from the canvas side, crisp natural reflections matching Beer.png and Can.png, energetic and youthful.
Text (verbatim, packaging only): "STEERSMAN", "4 MIX", "24 CASE".
Constraints: new round STEERSMAN logomark only; exactly four bottles in the carrier; exactly twenty-four cans in the open case in a visibly orderly 6x4 arrangement; one sealed 24 case; no people; no hands.
Avoid: prices, currency, contact details, phone numbers, email, website, social handles, old square logo, old Can.png label designs, invented flavors, extra products, loose fruit, splashes, bar scene, decorative ropes, illegible large text, gibberish packaging copy, watermarks, mockup grid, collage, cut-off packaging.
```

## Targeted correction prompt

```text
Use case: precise-object-edit
Asset type: final STEERSMAN Packs website product photograph
Edit target: the supplied generated STEERSMAN packaging image.
Primary request: Correct only the product counts and the internal arrangement of the existing four-pack carrier and open 24-case.
Required corrections:
1. Foreground mixed carrier: show exactly FOUR bottles total, arranged as a clean two-by-two group. There must be exactly four visible caps, exactly four necks, and exactly four bottle bodies: yellow Flying Bees, orange Dark Horse, green Hoppy Monster, purple Space Pirate. Remove the extra rear bottle/neck completely. Do not add any other bottle, can, cap, neck, or loose product around the carrier.
2. Open 24-case: show exactly TWENTY-FOUR identical pink current STEERSMAN hard soda cans in a clearly countable rectangular grid: SIX columns left-to-right by FOUR rows front-to-back. Every can top should be distinct and visible enough that the 6x4 arrangement is unmistakable. No hidden fifth row, no seventh column, no extra or missing cans. Widen or slightly rotate only the open tray if needed to reveal the full 6x4 grid.
3. Keep one sealed 24-unit case behind the open tray, unchanged.
Preserve invariants: keep the successful wide landscape framing, camera angle, navy-to-canvas studio backdrop, shadows, softbox lighting, condensation, cardboard fibers, amber glass, aluminum realism, palette, product label art, approved round STEERSMAN marks, and overall object positions as closely as possible.
Text invariants: the only large packaging text may remain exactly "STEERSMAN", "4 MIX", and "24 CASE". Keep those spellings unchanged and legible. Preserve the approved round STEERSMAN logomark.
Do not change: branding, label identities, color balance, background, surface, sealed-case placement, or photographic style.
Avoid: prices, currencies, contact details, website, social handles, old square logo, new copy, gibberish text, extra products, people, hands, fruit, splashes, watermark, collage.
```
