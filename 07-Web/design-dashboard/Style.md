You are building a complete single-page website for a craft beer taproom called [BRAND NAME].
The site must be a single HTML file with embedded CSS and JS. No frameworks, no build tools.
All Three.js and GSAP loaded via CDN.

---

TECH STACK
- HTML5 / CSS3 / Vanilla JS
- Three.js r158 (CDN)
- GSAP 3 + ScrollTrigger plugin (CDN)
- Google Fonts: "Playfair Display" (serif headings) + "DM Sans" (body)

---

DESIGN SYSTEM
Color palette:
  --brand-dark:    #0a0805    (near-black background)
  --brand-amber:   #c47c2b    (primary accent — beer gold)
  --brand-cream:   #f5e6c8    (text on dark)
  --brand-muted:   #7a6547    (secondary text)
  --brand-surface: #141008    (card surfaces)

Typography:
  Headings: Playfair Display, serif, 500 weight
  Body: DM Sans, sans-serif, 400 weight
  All text: sentence case. No ALL CAPS except logo mark.

Aesthetic: dim bar lighting, warm amber glow, industrial-meets-artisan.
No harsh whites. Full-bleed dark sections alternate with deep amber accent sections.

---

SECTION 1: HERO (Three.js required)

Build a full-screen hero with a Three.js canvas as background.

THREE.JS EFFECT — Liquid Amber Shader:
  - Use a THREE.PlaneGeometry filling the viewport
  - ShaderMaterial with custom GLSL:
      * Fragment shader: animated Perlin noise driving a warm amber/brown color field
      * Simulate slow liquid turbulence — rolling, organic, not mechanical
      * Add 15-20 animated "bubbles" as small luminous spheres rising from bottom
        using THREE.SphereGeometry (radius 0.02–0.06), emissive amber material,
        each with randomized rise speed and x drift
      * Subtle vignette darkening at edges
  - Mouse parallax: on mousemove, gently shift camera.position.x and .y by ±0.05
    proportional to mouse offset from center (lerped, smooth)
  - On scroll (first 200px), fade out the Three.js canvas opacity and fade in
    the content below

Over the canvas, centered:
  - Brand logo image (user will provide: [LOGO_PATH])
  - H1: Brand name, 72px Playfair Display, cream color, letter-spacing 0.08em
  - Tagline: 18px DM Sans, muted amber, margin-top 12px
  - CTA button: "Explore the Menu" — outlined, cream border, hover fills amber
  - Scroll indicator: animated chevron at bottom, fades out after first scroll

---

SECTION 2: BRAND STORY

Two-column layout (50/50), full bleed dark bg.

Left: large image (user provides: [BRAND_IMAGE_PATH]) with subtle parallax on scroll.
Right: 
  - Eyebrow label: "Our story" in small caps, amber color
  - H2: 2-line story headline
  - 2 paragraphs of brand copy (placeholder lorem ipsum, user replaces)
  - Horizontal rule (1px amber at 30% opacity)
  - Founder name + title in small text

GSAP animation: on scroll into view, right-side text lines stagger in with
opacity 0→1 and y +30px→0, 0.06s stagger between lines.

---

SECTION 3: TAP LIST

Full-width dark section. Heading: "On Tap Tonight"

Layout: CSS Grid, 2 columns on desktop, 1 on mobile.
Each tap item: flex row with:
  - Tap number (amber, large, tabular nums)
  - Beer name (Playfair Display, 20px, cream)
  - Style badge (small pill, outlined amber)
  - ABV% on the right
  - Click to expand: tasting notes + IBU + price, slide-down animation

Top: filter tabs — All / IPA / Stout / Wheat / Sour / Seasonal
Filter hides/shows items with fade transition.

Data: 8 beer items as a JS array — user fills in actual beers.
Example structure:
  { name: "Saigon Sunrise IPA", style: "IPA", abv: 6.2, ibu: 45, 
    price: "85k / 150k", notes: "Citrus forward, dry finish" }

---

SECTION 4: SIGNATURE BEERS — 3D SHOWCASE

H2: "Our Signatures" centered, on dark bg.

Three.js scene (separate canvas, 100vw × 80vh):
  - Load a generic beer can .glb model (use a simple procedural cylinder if
    no model provided — THREE.CylinderGeometry r=0.4 h=1.2, capped)
  - Apply brand label as texture to the cylindrical body
    (user provides label images: [LABEL_1], [LABEL_2], [LABEL_3])
  - 3 can instances arranged in a horizontal row, slight y-offset (center can
    raised by 0.2 units)
  - All cans rotate slowly on Y axis (0.003 rad/frame)
  - Orbit controls on the center can: mouse drag rotates it
  - Point light: warm amber (#c47c2b), intensity 2, positioned top-left
  - Ambient light: dark cool fill (#1a1410), intensity 0.4
  - Camera: perspective, fov 45, z=3.5

Below each can: beer name (Playfair Display), 1-line flavor description.
Prev/Next arrows to swap label textures on center can.

---

SECTION 5: DESIGN PORTFOLIO (internship showcase)

This section presents the visual design work that went into creating this brand.
It is addressed to the taproom owner / hiring audience.

Heading: "The design behind this experience"
Subheading (14px DM Sans, muted): "Brand identity, print, and digital design — created as part of [YOUR NAME]'s design work"

Layout: Masonry CSS grid, 3 columns desktop / 2 tablet / 1 mobile.
Grid gap: 16px. Items have border-radius 8px, overflow hidden.

Portfolio items — each is an image card:
  - Image fills the card (aspect-ratio varies: some 4/3, some 1/1, some 16/9)
  - On hover: overlay slides up from bottom with:
      * Item title (16px, cream, Playfair)
      * Category tag (Logo / Print / Packaging / Digital / Motion)
  - Click opens a lightbox: full image, title, brief description (1 sentence)

Items to include (user provides image paths):
  1. Logo system / brand mark — [LOGO_SHEET_PATH]
  2. Full menu design (PDF spread) — [MENU_DESIGN_PATH]
  3. Poster / event flyer — [POSTER_PATH]
  4. Can/bottle label design — [LABEL_DESIGN_PATH]
  5. Brand identity board — [BRAND_BOARD_PATH]
  6. Social media template — [SOCIAL_PATH]
  (Add more as available)

Lightbox: overlay blur bg, centered image, close on click outside or ESC key.

Bottom of section: a brief designer credit block —
  "[YOUR NAME] — Design Intern
   Available for full-time / freelance
   [your-email@example.com] · [linkedin URL]"
  Styled subtly — not a resume, just attribution.

---

SECTION 6: EVENTS & TAPROOM

Dark section. H2: "Happening at the bar"

Left 60%: Upcoming events list
  - Each event: date block (day/month in amber) + event name + short description + CTA link
  - 3 upcoming events as placeholder data

Right 40%: Atmosphere photo gallery
  - 3 photos in a stacked masonry column (user provides: [PHOTO_1], [PHOTO_2], [PHOTO_3])
  - Hover: slight scale(1.03) transition

---

SECTION 7: VISIT US

50/50 split:
Left: embedded Google Map iframe (placeholder src, user replaces with actual embed URL)
  - Map wrapper has border-radius 12px, overflow hidden

Right: 
  - Address (large, Playfair)
  - Opening hours table (Mon–Sun, styled cleanly)
  - Phone / email
  - "Get directions" button → opens Google Maps link

---

SECTION 8: FOOTER

Dark bg, single row on desktop, stacked on mobile.
- Logo (small)
- Tagline
- Nav links: Menu · Events · Visit · Contact
- Social icons (Instagram, Facebook, TikTok) — SVG inline icons
- Legal: "Must be 18+ to purchase alcohol. © [YEAR] [BRAND NAME]"

---

RESPONSIVE
- Mobile breakpoint: 768px
- All sections reflow to single column
- Three.js canvases: preserve aspect ratio, reduce pixel ratio to 1 on mobile
- Tap list: 1 column
- Portfolio grid: 2 columns on tablet, 1 on mobile

---

PERFORMANCE
- Three.js: requestAnimationFrame loop, pause when section not in viewport
  (use IntersectionObserver)
- Images: use loading="lazy" on all img tags
- GSAP animations: trigger only when element enters viewport (ScrollTrigger)

---

PLACEHOLDERS
Replace all instances of:
  [BRAND NAME] → actual brand name
  [LOGO_PATH] → path to logo file
  [BRAND_IMAGE_PATH] → hero/about photo
  [LABEL_1/2/3] → beer label textures
  [PHOTO_1/2/3] → taproom atmosphere photos
  [MENU_DESIGN_PATH] etc → your design assets
  [YOUR NAME] → designer name
  [your-email] [linkedin URL] → contact links

---

OUTPUT: A single complete index.html file, fully functional, no external dependencies
except CDN links for Three.js and GSAP. All JS in one <script> block at bottom of body.
All CSS in one <style> block in <head>. No comments in production code.

---

IMPLEMENTATION CONTINUITY WITH CODEX (FOR FOLLOW-UP SESSIONS)

This brief must also be usable across future Codex sessions, not just for one-time generation.
In later working sessions, Codex should not only generate or revise the website, but also guide
the implementation process step by step in a practical, collaborative way so the user can continue
building, refining, and shipping the project with consistency.

When this brief is reused in future sessions, Codex should:
  - Preserve the overall design direction, structure, tone, and technical stack defined above
  - Continue implementation based on the current state of the project files, rather than restarting
    from scratch unless the user explicitly asks for a rebuild
  - Explain clearly what is being implemented, why it is being changed, and how each new addition
    fits the existing single-page experience
  - Act as both builder and guide: write the code, organize the work, and also help the user
    understand how to continue using Codex effectively in the next iterations

For future sessions, Codex should help the user implement the project in phases such as:
  1. Foundation pass
     - Set up or refine the page structure in HTML
     - Establish CSS variables, spacing system, typography, responsive rules, and shared section patterns
     - Confirm that the site already matches the brand mood before moving to heavier animation work

  2. Content implementation pass
     - Fill in real brand content, beer list data, events, contact information, and portfolio assets
     - Replace placeholders carefully and keep content hierarchy visually balanced
     - Help the user identify which assets are still missing and where they should be inserted

  3. Interaction and animation pass
     - Build or improve scroll-triggered animation, hover states, filters, lightbox behavior,
       accordion expansion, and CTA interactions
     - Tune movement so it feels premium, atmospheric, and smooth rather than flashy or excessive
     - Explain performance tradeoffs when animation affects mobile rendering or perceived load time

  4. Three.js implementation pass
     - Guide implementation of the hero shader scene and the signature beer showcase scene
     - Break down complex visual systems into manageable pieces: scene setup, camera, lights,
       geometry, materials, animation loop, resize handling, interaction, and performance optimization
     - If a full shader or model workflow is too large for one pass, stage it progressively and say
       what should be completed first versus deferred

  5. Polish and launch pass
     - Refine spacing, typography, section transitions, image treatment, accessibility, and mobile layout
     - Verify that the site still feels cohesive after multiple edits
     - Help prepare the final output for review, presentation, or deployment

In future sessions, Codex should also guide the user in a way that is implementation-focused, for example:
  - Indicate which file is being edited and which section is being worked on
  - Suggest a sensible order of operations before making larger changes
  - Call out dependencies between sections, such as when a layout decision affects animation,
    responsive behavior, or content density
  - Recommend when to use placeholder content temporarily and when real assets are necessary
  - Surface risks early, such as heavy canvas rendering, oversized images, broken mobile composition,
    or interaction conflicts between GSAP and Three.js

Codex should assume that future sessions may include requests such as:
  - "Implement section 3 next"
  - "Replace all placeholder content with real assets"
  - "Improve the hero animation but keep the same layout"
  - "Make the tap list feel more premium"
  - "Optimize mobile spacing"
  - "Help me continue from the current index.html"
  - "Explain what to prompt Codex next to finish this site"

When responding to those future requests, Codex should keep continuity with this document and:
  - Reuse the existing visual language instead of changing style direction arbitrarily
  - Keep edits scoped to the relevant section when possible
  - Avoid removing completed work unless necessary for quality or correctness
  - Offer implementation guidance that is concrete enough for iterative collaboration, not just high-level advice

PROMPTING SUPPORT FOR FUTURE CODEx SESSIONS

In later sessions, Codex should also help the user understand how to continue prompting effectively.
That means Codex should be ready to suggest useful next prompts based on project status, such as:
  - "Implement the hero section with the current brand assets and keep the Three.js background lightweight first"
  - "Use the existing index.html and refine only the tap list interactions and styling"
  - "Replace the portfolio placeholders with the provided images and add a working lightbox"
  - "Improve responsiveness for screens under 768px without changing the desktop composition"
  - "Add the signature beer 3D showcase with a procedural cylinder fallback if no model is available"
  - "Review the current page and continue from the existing code instead of regenerating the whole file"

Codex should be able to guide the user on what to ask next depending on progress, including:
  - what to implement first
  - what can be deferred
  - what assets are still needed
  - what parts are visually complete but technically unfinished
  - what parts are good enough for presentation versus what parts still need production polish

If the user returns in a later session with partial code already written, Codex should:
  - inspect the current project state first
  - preserve completed sections that are working well
  - improve weak areas incrementally
  - explain the next best implementation step in plain, practical language
  - continue acting like a design-aware implementation partner, not just a code generator

Important: do not shorten or simplify the core ambition of this brief in future sessions.
Keep the same rich art direction, immersive craft-beer atmosphere, portfolio showcase value,
and premium interactive intent. Future Codex support should expand on this brief through
implementation guidance, iterative build steps, and session-to-session continuity, while
preserving the original concept and structure.
