# Hard Soda v4 - built-in Image Gen prompts

One built-in Image Gen job was run per SKU. Each job created a blank, photorealistic, short wide-body 330 ml aluminum can for exact deterministic label compositing.

Shared prompt constraints:

- straight front elevation, centered and symmetrical
- very short, stout silhouette; target height-to-width ratio 1.45:1
- product-color coated body with realistic silver rims
- no label, graphic, text, logo, tilt, crop, shadow, reflection, props, or watermark
- perfectly flat chroma-key background

SKU color references came from `label-1.png` through `label-4.png`: Peach maroon, Tropical Punch navy, Mango deep green, and Pink Guava dark plum. Peach, Tropical Punch, and Pink Guava used `#00FF00`; Mango was regenerated on `#FF00FF` to prevent green-edge loss.

The final compositor normalizes all silhouettes to 1.22:1, preserves the PDF crop aspect ratio, centers it at 52% of the can height, and applies cylindrical shading without regenerating label text or artwork.
