# Steersman brochure v4

Only the blue backgrounds around the beer bottles and hard soda cans were removed. Page layout and live text are retained from v3.

Deliverables: A4 landscape 297 x 210 mm PDF with vector text and separate image placements; two lossless PNGs at 600 DPI. The PNG export resolution does not create additional detail beyond the source photography. Use the PDF as the preferred print master. Files are at trim size, without added bleed.

Beer background extraction used the built-in image_gen tool, with prompts requesting unchanged labels, composition and product colors, removal of blue backgrounds, and real alpha transparency. The can extraction returned a baked checkerboard, so the final PDF uses native vector clipping around each original can silhouette to preserve its artwork. Mango retains its yellow flesh edit. Discarded can extraction images are not used in the PDF.
