# Hard Soda realism v6 prompts

Mode: built-in ImageGen, one edit call per flavor.

Inputs for every call:

- Image 1: current approved transparent product master for that flavor; authoritative for silhouette and label.
- Image 2: `Package to understand Steerman/Can.png`; lighting, material, and can-construction reference only.

Shared prompt:

```text
Use case: product-mockup
Asset type: isolated website product master
Primary request: Edit Image 1 into a genuinely photorealistic studio product photograph of the same {FLAVOR} hard soda can. Image 1 is the authoritative edit target for the exact current approved squat 330 ml silhouette, centered front view, label, new STEERSMAN wordmark/logo, illustration, product name, ABV, and 330 ML. Image 2 is lighting/material reference only: match its realistic short aluminum-can construction, brushed silver lid and bottom rims, matte printed aluminum texture, subtle microtexture, dimensional shoulder, controlled softbox highlights, gentle rim light, fine contactless studio reflections, and believable metal edges.
Composition/framing: exactly one short wide 330 ml can, perfectly upright and straight-on, symmetrical, centered horizontally and vertically, generous even padding, camera at label midpoint, no perspective tilt, no crop.
Scene/backdrop: perfectly flat solid #00ff00 chroma-key background for removal. One uniform color only, no floor, no horizon, no cast shadow, no contact shadow, no reflection, no gradient, no texture, no lighting variation.
Materials/textures: {BODY_COLOR}; realistic matte printed aluminum body; premium brushed silver metal lid/rims; lighting should reveal cylindrical form without reducing graphic clarity.
Text (verbatim): {EXACT_TEXT}
Constraints: preserve Image 1's exact approved squat proportions and front label composition. Preserve every visible label element, exact new logo/wordmark, graphic, spelling, numbers and colors. Change only material realism, lighting, and metal construction. The can must remain the same physical height-to-width ratio as Image 1, never tall or slim. All front artwork remains centered.
Avoid: redesign, invented graphics, old circular logo, label warping, duplicated text, blank label areas, tall can, slim can, side view, rotated can, perspective tilt, dents, condensation, droplets, floor, shadow, reflection, watermark. Do not use neon #00ff00 anywhere on the can.
```

Flavor substitutions:

- Peach: `deep burgundy matte ink`; `STEERSMAN BREWERY`, `PEACH HARD SODA`, `5.5% ABV (330 ML)`.
- Tropical Punch: `deep navy blue matte ink`; `STEERSMAN BREWERY`, `TROPICAL PUNCH HARD SODA`, `6.9% ABV (330 ML)`.
- Mango: `deep forest green matte ink`; `STEERSMAN BREWERY`, `MANGO HARD SODA`, `4.9% ABV (330 ML)`.
- Pink Guava: `deep plum matte ink`; `STEERSMAN BREWERY`, `PINK GUAVA HARD SODA`, `4.9% ABV (330 ML)`.

Post-process: `remove_chroma_key.py --auto-key border --soft-matte --transparent-threshold 12 --opaque-threshold 220 --despill --edge-contract 1`.
