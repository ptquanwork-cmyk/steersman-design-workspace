# Wayne 10.10 — V8

V8 keeps V7's composition and applies only the requested photographic adjustments:

- Both side cutouts: subtle brightness increase (RGB gain 1.06, offset 1). The source dimensions, placements, poses and cutout transparency remain identical.
- The two central bottle bodies: conventional luminance sharpening, using the same photographic pixels and the same placement, size and rotation. No graphic is redrawn, replaced or generated.

The central portrait, hands and shirt remain unchanged. All alpha masks, cream outlines, background artwork, typography, menu signs, logos and layout remain unchanged. V7 is retained separately.

Deliverables:
- `Wayne-10.10-V8-Light-and-Clarity-1080x1350.png`: lossless feed export.
- `Wayne-10.10-V8-Light-and-Clarity-1080x1350.jpg`: quality 98, 4:4:4 JPEG.
- `Wayne-10.10-V8-Light-and-Clarity-2160x2700.png`: 2x export.
- `Wayne-10.10-V8-Light-and-Clarity-Layers.svg`: self-contained source collage with embedded raster layers.
- `Adjusted-Assets`: brightened side cutouts, sharpened bottle bodies and transparent central cutout.
- `adjustments.json` and `verification.json`: processing settings, unchanged scene geometry and alpha masks, unchanged central portrait pixels, protected artwork checks and export decode/dimensions.

Sharpening improves the existing edge contrast. It does not synthesize missing photographic or label details.
