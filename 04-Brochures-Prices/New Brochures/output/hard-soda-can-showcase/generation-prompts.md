# Hard Soda 330 ml can showcases

Mode: built-in image_gen. Use case: product-mockup. Each image was generated separately with two references: `Can size.jpg` for can shape, framing and studio light; the matching `label-source-N.png` for Steersman artwork.

## Shared final prompt

Create one photorealistic studio product photograph of a STEERSMAN BREWERY {FLAVOR} HARD SODA 330 ml aluminum can. Input image 1 is the can geometry and lighting reference only: copy its tall 330 ml silhouette, width-to-height proportion about 1:1.79, central placement, head-on view, black tapered shoulder, narrow silver top lip, rounded silver bottom rim, white seamless background, soft balanced studio lighting and subtle grounding shadow. Do not use any Bad Dogs artwork or words. Input image 2 is the matching label artwork to wrap around the lower straight body. Preserve the original label palette, STEERSMAN BREWERY logotype, fruit and character illustration, {FLAVOR} HARD SODA title, {ABV} ABV (330 ML), typography, color and visual hierarchy. Front center of the supplied label faces the camera. Wrap naturally around the cylinder with believable edge foreshortening; no flat pasted rectangle. Keep artwork crisp and readable. Entire can visible, large and centered within a 16:9 white composition, matching input image 1's scale and photographic realism. Only the can and a faint natural shadow. No fruit, ice, condensation, hands, glass, props, extra text, extra logo, pedestal or watermark.

## Variant inputs

| Output | Label reference | Flavor | ABV | Palette |
|---|---|---|---|---|
| `steersman-peach-330ml.png` | `label-source-1.png` | PEACH | 5.5% | Dark burgundy and pink |
| `steersman-tropical-punch-330ml.png` | `label-source-2.png` | TROPICAL PUNCH | 6.9% | Deep navy and cyan |
| `steersman-mango-330ml.png` | `label-source-3.png` | MANGO | 4.9% | Forest green and yellow |
| `steersman-pink-guava-330ml.png` | `label-source-4.png` | PINK GUAVA | 4.9% | Guava pink and dark purple |

## V2 edit prompt

Mode: built-in image_gen edit, one call per can. The corresponding V1 PNG was the edit target; the matching `label-source-N.png` and the user's shoulder/body crop were references. Tropical Punch also used the user's side-icon crop as an exclusion reference.

Edit the existing photorealistic STEERSMAN BREWERY {FLAVOR} HARD SODA 330 ml can showcase. Make the entire exposed upper shoulder and neck bright natural silver aluminum with realistic metallic highlights, preserving the silver lid and bottom rim. Start the colored label exactly at the level horizontal transition where the tapered shoulder meets the straight cylindrical body. Preserve the 330 ml silhouette, centered front artwork, logo, flavor name, ABV text, white seamless background, lighting, satin label finish and subtle grounding shadow. One can only, no props or extra text.

Tropical Punch addition: show only the centered front label design with the STEERSMAN BREWERY logo, tropical fruit and skeleton graphic, TROPICAL PUNCH HARD SODA and 6.9% ABV (330 ML). Remove the side icons and information plus the vertical STEERSMAN YOUR OWN WAY lettering from the visible face. Extend plain navy label color naturally around the visible curved sides.

V2 outputs are the four `steersman-*-330ml-v2.png` files. The V1 PNGs remain as the originals.

## V3 edit prompt for Peach and Pink Guava

Mode: built-in image_gen edit, one call per flavor with the V2 can as edit target and Tropical Punch V2 as geometry/label-height reference. The user's close-ups mark the surplus silver shoulder band.

Correct the colored label being too short: raise its horizontal top edge, extend the straight cylindrical printed body upward, and shorten only the surplus exposed silver band below the shoulder. Keep total can height and width, silver material, bottom rim, original front graphic, logo, flavor and ABV text, white background, shadow and studio light. Use the Tropical Punch image only for geometry; retain each flavor's own artwork and palette.

Selected outputs after this edit: `steersman-peach-330ml-v3.png`, `steersman-pink-guava-330ml-v3.png`. Tropical Punch remains at V2; Mango's later edge correction is recorded below.

## Brochure cutouts and Mango edge correction

The four approved can photos were passed separately to built-in image_gen as background-extraction edits with `transparent_background: true`. The prompt preserved each can and its front artwork, removed only the white studio background and grounding shadow, and placed the can on a portrait 2:3 transparent canvas. The resulting PNGs are in `web-cutouts/` and are installed in all three regional brochure sites.

For Mango, an additional precise-object-edit removed the thin yellow side-label slivers from the left and right edges, extending the adjacent dark green print color to the curved silhouette. The corrected landscape showcase is `steersman-mango-330ml-v3.png`; the corrected portrait transparent image is `web-cutouts/hard-soda-mango.png`.
