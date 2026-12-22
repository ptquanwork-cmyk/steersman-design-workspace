# Wayne 10.10 — V6

V6 preserves V5's composition, blue/yellow/red palette, copy, logos, menu signs, photograph positions and scale. V5 and the earlier versions are retained separately.

Changes: smooth the alpha boundaries of the three photographic cutouts and their cream outlines; restore the missing right neckline of the central Wayne photograph from the original photo. No generated facial, neck or bottle pixels are used. Original photographic RGB is unchanged; only the cutout transparency is adjusted. The original crop coordinates are fixed so smoothing cannot move or resize the subjects.

Deliverables:
- `Wayne-10.10-V6-Smooth-Cutouts-1080x1350.png`: lossless social-feed export.
- `Wayne-10.10-V6-Smooth-Cutouts-1080x1350.jpg`: JPEG social-feed export, quality 98, 4:4:4 chroma.
- `Wayne-10.10-V6-Smooth-Cutouts-2160x2700.png`: 2x export.
- `Wayne-10.10-V6-Smooth-Cutouts-Layers.svg`: self-contained collage source. Photographs and existing artwork are embedded raster layers; text remains part of the preserved artwork.
- `Original-Photos-and-Cutouts`: supplied JPEG originals and transparent PNG cutouts.
- `verification.json`: image decode/dimensions, unchanged source RGB, unchanged artwork outside the photo band and unchanged menu interiors.

The 2x export preserves the original photographic detail. It does not invent detail missing from the supplied JPEGs.
