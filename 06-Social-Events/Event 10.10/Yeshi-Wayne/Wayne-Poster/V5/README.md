# Wayne V5 — Rebuild from original photography

V5 replaces all generated Wayne portraits and all patched bottles with original photograph cutouts.

Sources:
- Main: a5e68da7e8df688131ce1.jpg — actual Wayne holding both beers at face height.
- Left: 66d7439d26e5a6bbfff46.jpg.
- Right: 13ba8ef1eb896bd7329810.jpg.
All photos are from the supplied Wayne Picture folder, 1920 x 2560.

Person and product fidelity:
- Original photograph RGB is preserved in the transparent master cutouts.
- Background isolation changes alpha only. No generated face, beauty retouch, jaw change, skin whitening, pose reconstruction, label redraw or perspective warping.
- Wayne and the beers are cut as a single original photographic object for each pose.
- Final placement uses uniform scale and cropping only; bottle artwork and labels remain original.
- The latest instruction to keep the photos unedited supersedes V2/V3 beauty changes. V1–V4 remain saved unchanged.
- Visual detail uses the original photograph resolution and Lanczos rendering, without synthesizing missing facial or label detail.

Design:
- Existing blue/yellow/red/cream direction, copy and layout retained.
- Original V4 header, footer, logos and native Mandarin menu-sign pixels reused.
- ImageGen is used only to restore empty background behind the removed generated portraits.
- The original photo proportions require a fresh collage arrangement. Both main beer labels remain visible.
- Header and footer outside the photo area and the Mandarin menu interiors were checked against V4.

Deliverables:
- PNG/JPG 1080 x 1350.
- PNG 2160 x 2700 rendered from the layered composition and full-resolution photo assets.
- Self-contained SVG with separate background, photography and preserved menu layers. Approved lettering remains raster artwork; this is not editable vector typography.
- Three transparent master cutouts, retaining original photograph pixels.
- verification.json and original-pixel-check.json.

Mask analysis references:
https://github.com/danielgatis/rembg/blob/main/rembg/sessions/u2netp.py
https://github.com/danielgatis/rembg/blob/main/rembg/sessions/base.py

ImageGen background prompt is included in background-prompt.txt.

