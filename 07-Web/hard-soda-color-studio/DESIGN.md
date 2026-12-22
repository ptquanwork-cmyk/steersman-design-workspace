# Steersman Color Studio

Product UI for Steersman packaging review. The supplied label is the source of truth.

Neutral pale green work surface, white control sheet, charcoal type; color belongs to the product. System Segoe UI supports Vietnamese. Deliberately quiet controls with numbered stages and a large product viewport.

DESIGN_VARIANCE 5 / MOTION_INTENSITY 2 / VISUAL_DENSITY 6.

Buildless ES modules with vendored Three.js 0.186.1, no runtime CDN calls. SVG glyphs and original vectors come from the supplied PDF. The background editor changes one full-page fill. An explicit advanced editor can recolor original ink tokens, with per-color and whole-label HSL controls, while retaining exact vector geometry. PNG/3D are RGB concept previews; SVG retains source vector geometry at 204 x 88 mm. The model uses the exact label circumference and approximate can shoulders from the supplied can reference, not a production CAD file.

AI color directions are curated at authoring time. No fake AI generation button or hidden API key. Client-side color editing, URL sharing and browser persistence.
