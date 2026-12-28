"""Ref-match labels (Option 3 / 4): a close copy of the LEFT reference bottle.
Options 1-2 (build.py) are left untouched.

  py -3.12 -I prep_ref.py   # once: engraved fisherman -> work/engraving.json
  py -3.12 -I build_ref.py  # -> output/...Option3/4... svg + exact 64x88 mm pdf + png

Proportions measured on the reference (fractions of label height H = 88 mm):
logo 0.05-0.25, beanie under the logo, eyes ~0.42, navy ribbon 0.60-0.76 tilted ~5 deg up to the
right with ~0.12H caps, red band 0.76-0.84, "A PROPER / PUB ALE" 0.89 / 0.93, rounded-shoulder oval,
navy double border, thick navy cap at the top, fine sunburst lines behind the head.
"""
import json, asyncio, math, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))     # -I drops the script dir
import build
from build import Font, mix, NAVY, RED, CREAM, W, H, CX, CY, OUT, logo, export

E = json.load(open(Path(__file__).parent / "work/engraving.json"))
NEXP = 2.2                                   # superellipse exponent: soft oval, slightly fuller shoulders than an ellipse
DCAP = 5.0                                   # depth of the navy top cap below the field top

HERO = Font("Archivo-VF.ttf", wght=800, wdth=62)
BAND = Font("Archivo-VF.ttf", wght=700, wdth=78)
TAG = Font("Archivo-VF.ttf", wght=800, wdth=72)

def se(inset=0.0, dy=0.0, n=1440):
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    c, s = np.cos(t), np.sin(t)
    x = CX * np.sign(c) * np.abs(c) ** (2 / NEXP)
    y = CY * np.sign(s) * np.abs(s) ** (2 / NEXP)
    gx = np.sign(x) * np.abs(x / CX) ** (NEXP - 1) / CX
    gy = np.sign(y) * np.abs(y / CY) ** (NEXP - 1) / CY
    L = np.hypot(gx, gy)
    px, py = CX + x - inset * gx / L, CY + y - inset * gy / L + dy
    return "M" + "L".join(f"{a:.3f},{b:.3f}" for a, b in zip(px, py)) + "Z"

def rot(svg, deg, cx, cy):
    return f'<g transform="rotate({deg} {cx} {cy})">{svg}</g>'

def band_path(x0, x1, yt, yb, bow):
    return f"M{x0},{yt} Q{(x0 + x1) / 2},{yt - 2 * bow} {x1},{yt} L{x1},{yb} Q{(x0 + x1) / 2},{yb - 2 * bow} {x0},{yb}Z"

def rays(cx, cy, step=3.0, r=70, color=None):
    d = "".join(f"M{cx},{cy}L{cx + r * math.cos(math.radians(a)):.2f},{cy + r * math.sin(math.radians(a)):.2f}"
                for a in np.arange(0, 360, step))
    return f'<path fill="none" stroke="{color}" stroke-width="0.13" d="{d}"/>'

def engraving(top_y, k, tones):
    """k = mm per source px; top_y = where the top of the beanie lands."""
    tx = CX - E["size"][0] / 2 * k
    ty = top_y - E["top"] * k
    g = [f'<g transform="translate({tx:.3f},{ty:.3f}) scale({k / E["up"]:.6f})">']
    for name in ("base", "tint", "ink"):
        g.append(f'<path fill="{tones[name]}" d="{"".join(E["layers"][name])}"/>')
    return "".join(g) + "</g>"

def jack(cx, top, width, tones):
    """client's Jack logo as one piece: traced head + the vector badge back on its hat (same spot as the sketch)."""
    J, L = build.J, build.LPX
    k = width / (J["size"][0] / J["up"])                 # mm per original sketch px
    tx, ty = cx - width / 2, top
    g = [f'<g transform="translate({tx:.3f},{ty:.3f}) scale({k / J["up"]:.6f})">']
    for name in ("base", "light", "mid", "ink"):
        g.append(f'<path fill="{tones[name]}" d="{"".join(p[0] for p in J["layers"][name])}"/>')
    g.append("</g>")
    return "".join(g), logo(tx + (L["x"] + L["w"] / 2) * k, ty + L["y"] * k, L["w"] * k)[0]

# ---------- geometry (mm) ----------
JACK_W, JACK_TOP = 46.0, 5.2                # boss: "more white space, my logo in the middle" -> whole Jack logo, cream all round
RIB = dict(cy=59.6, h=14.4, ang=-5.0, bow=0.8)          # navy hero ribbon
RED_B = dict(cy=70.1, h=6.6, ang=-5.5, x0=9.5, x1=54.5)  # red band (main piece)
TEXT = {3: ("GEORDIE", "BROWN ALE"), 4: ("CAP’ JACK’S", "GEORDIE BROWN ALE"), 5: ("GEORDIE", "BROWN ALE"), 6: ("GEORDIE", "BROWN ALE")}
HEAD = dict(cy=33.0, rx=24.0, ry=26.0, bottom=53.0)   # option 5 (client-approved): Jack face in an oval under the top logo
FULL = dict(top=9.0, w=44.0)                # option 6: FULL Jack logo (head + its hat badge), no top logo, fills navy cap<->ribbon
KICKER = {3: "CAP’N JACK’S"}               # client 2026-12-05: small line above GEORDIE, same size as BROWN ALE
RIB_K = dict(cy=57.0, h=19.6)              # taller ribbon for the kicker; bottom edge stays at 66.8 so the red band is untouched
DATES = {3: dict(lift=4.0, jack_w=42.5, top=75.2, mid=79.1)}   # client 2026-12-28: blank space for production + expiry date in the foot of the oval; ribbons move up, tagline on 1 line
REF_EXACT = {5, 6}                             # Wayne: "exact the same like the left one, just change beer name" -> ref fisherman, navy cap, logo on top

def label(opt):
    hero_txt, band_txt = TEXT[opt]
    kick = KICKER.get(opt)
    RIB = dict(globals()["RIB"], **(RIB_K if kick else {}))
    dt = DATES.get(opt)
    lift = dt["lift"] if dt else 0.0
    RIB["cy"] -= lift
    yt, yb = RIB["cy"] - RIB["h"] / 2, RIB["cy"] + RIB["h"] / 2
    ady = (-1.5 if kick else 0.0) - lift          # lift ABV/IBU clear of the taller ribbon
    o = [f'<defs>'
         f'<clipPath id="die"><path d="{se(0.6)}"/></clipPath>'
         f'<clipPath id="field"><path d="{se(2.8)}"/></clipPath>'
         f'<clipPath id="inner"><path d="{se(3.7)}"/></clipPath>'
         f'<clipPath id="inner-s"><path d="{se(3.7, DCAP)}"/></clipPath>'
         f'<clipPath id="above-rib"><rect x="-20" y="-20" width="{W + 40}" height="{yt + 20 + 1.0}" '
         f'transform="rotate({RIB["ang"]} {CX} {RIB["cy"]})"/></clipPath>'
         f'</defs>']
    tones = {"base": CREAM, "light": mix(CREAM, NAVY, 0.16), "mid": mix(CREAM, NAVY, 0.45), "ink": NAVY}
    ref = opt in REF_EXACT
    if ref:
        # client: face must be THEIR Jack, shown whole as in their logo (hat badge included); its cut-off bottom tucks under the ribbon
        if opt == 5:   # face only: his (erased) hat badge hides under the big top logo
            lg, lh = logo(CX, 4.8, 41.0)
            head = (f'<clipPath id="head"><ellipse cx="{CX}" cy="{HEAD["cy"]}" rx="{HEAD["rx"]}" ry="{HEAD["ry"]}"/></clipPath>'
                    f'<g clip-path="url(#head)">{build.portrait(CX, 4.8 + lh / 2, HEAD["bottom"], tones)}</g>')
            badge = lg
        else:          # whole Jack logo, his own hat badge is the only logo
            head, badge = jack(CX, FULL["top"], FULL["w"], tones)
    else:
        head, badge = jack(CX, JACK_TOP, dt["jack_w"] if dt else JACK_W, tones)

    # border: cream rim, navy ring, cream field
    o.append(f'<path fill="{CREAM}" d="{se(0)}"/><path fill="{NAVY}" d="{se(0.6)}"/><path fill="{CREAM}" d="{se(2.8)}"/>')
    # sunburst + engraved fisherman (inside the keyline, above the ribbon)
    o.append(f'<g clip-path="url(#inner)"><g clip-path="url(#above-rib)">'
             f'{rays(CX, 34.0 if ref else 30.0, color=mix(CREAM, NAVY, 0.22 if ref else 0.16))}{head}</g></g>')
    kl = f'fill="none" stroke="{NAVY}" stroke-width="0.32"'
    if ref:   # thick navy cap behind the logo (field minus the field shifted down), keyline follows it
        o.append(f'<path clip-path="url(#die)" fill-rule="evenodd" fill="{NAVY}" d="{se(0.6)} {se(2.8, DCAP)}"/>'
                 f'<g clip-path="url(#inner-s)"><path {kl} d="{se(3.7)}"/></g>'
                 f'<g clip-path="url(#inner)"><path {kl} d="{se(3.7, DCAP)}"/></g>')
    else:
        o.append(f'<path {kl} d="{se(3.7)}"/>')     # thin navy keyline inside the ring
    # ABV / IBU in the small side blocks beside the beard (where the ref has fine print)
    ax = 9.4 if dt else 8.3              # higher up the oval is narrower: move in so the patch clears the keyline
    for x, small, big in ((ax, "ABV", "5.5%"), (W - ax, "IBU", "25")):
        # ponytail: fixed y, above the widest part of the beard and clear of the tilted ribbon (~50 mm at right)
        o.append(f'<rect x="{x - 3.7}" y="{35.4 + ady}" width="7.4" height="{10.4 if dt else 9.2}" fill="{CREAM}"/>')
        o.append(f'<path stroke="{RED}" stroke-width="0.35" d="M{x - 2.3},{35.9 + ady}h4.6M{x - 2.3},{44.0 + ady}h4.6"/>')
        o.append(TAG.text(small, 1.5, x, 38.5 + ady, track=0.35, fill=NAVY)[0])
        o.append(HERO.text(big, 2.7, x, 42.6 + ady, track=0.15, fill=NAVY)[0])

    # red band (drawn first: its folded tails tuck under the navy ribbon)
    rb = dict(RED_B, cy=RED_B["cy"] - lift); rt, rbt = rb["cy"] - rb["h"] / 2, rb["cy"] + rb["h"] / 2
    dark = mix(RED, "#000000", 0.38)
    tails = (f'<path fill="{RED}" d="M{rb["x0"] + 2},{rt + 1.4} L{rb["x0"] - 3.6},{rt + 1.4} L{rb["x0"] - 2.1},{(rt + rbt) / 2 + 0.7} '
             f'L{rb["x0"] - 3.6},{rbt + 1.4} L{rb["x0"] + 2},{rbt + 1.4}Z"/>'
             f'<path fill="{RED}" d="M{rb["x1"] - 2},{rt + 1.4} L{rb["x1"] + 3.6},{rt + 1.4} L{rb["x1"] + 2.1},{(rt + rbt) / 2 + 0.7} '
             f'L{rb["x1"] + 3.6},{rbt + 1.4} L{rb["x1"] - 2},{rbt + 1.4}Z"/>'
             f'<path fill="{dark}" d="M{rb["x0"]},{rbt} L{rb["x0"] + 0.01},{rbt + 1.4} L{rb["x0"] + 2},{rbt + 1.4}Z'
             f'M{rb["x1"]},{rbt} L{rb["x1"] - 0.01},{rbt + 1.4} L{rb["x1"] - 2},{rbt + 1.4}Z"/>')
    main = (f'<path fill="{CREAM}" d="{band_path(rb["x0"] - 0.45, rb["x1"] + 0.45, rt - 0.45, rbt + 0.45, 0.6)}"/>'
            f'<path fill="{RED}" d="{band_path(rb["x0"], rb["x1"], rt, rbt, 0.6)}"/>'
            f'<path fill="none" stroke="{CREAM}" stroke-width="0.2" d="M{rb["x0"]},{rt + 0.75} Q{CX},{rt + 0.75 - 1.2} {rb["x1"]},{rt + 0.75}'
            f'M{rb["x0"]},{rbt - 0.75} Q{CX},{rbt - 0.75 - 1.2} {rb["x1"]},{rbt - 0.75}"/>')
    cap = 3.9 if opt == 4 else 4.4
    btxt = BAND.text(band_txt, cap, CX, rb["cy"] + cap / 2 - 0.25, track=0.4 if opt == 4 else 0.8, maxw=42, fill=CREAM)[0]
    o.append(f'<g clip-path="url(#die)">{rot(tails + main + btxt, rb["ang"], CX, rb["cy"])}</g>')     # tails fold over the border like the ref

    # navy hero ribbon: cream outline, merges into the navy ring like the ref
    outline = f'<path fill="{CREAM}" d="{band_path(-12, W + 12, yt - 0.5, yb + 0.5, RIB["bow"])}"/>'
    rib = f'<path fill="{NAVY}" d="{band_path(-12, W + 12, yt, yb, RIB["bow"])}"/>'
    o.append(f'<g clip-path="url(#field)">{rot(outline, RIB["ang"], CX, RIB["cy"])}</g>'
             f'<g clip-path="url(#die)">{rot(rib, RIB["ang"], CX, RIB["cy"])}</g>')     # navy runs into the ring seamlessly
    hcap = 9.8 if kick else 10.4
    hy = yb - 2.0 if kick else RIB["cy"] + hcap / 2 - 0.15     # baseline
    if kick:   # CAP'N JACK'S: same font/size/tracking as BROWN ALE, cream on the navy ribbon
        o.append(rot(BAND.text(kick, 4.4, CX, hy - hcap - 1.5, track=0.8, maxw=42, fill=CREAM)[0], RIB["ang"], CX, RIB["cy"]))
    htxt = HERO.text(hero_txt, hcap, CX, hy, track=0.25 if opt == 4 else 0.5, maxw=54, fill=CREAM)[0]
    o.append(rot(htxt, RIB["ang"], CX, RIB["cy"]))

    if dt:
        # tagline on 1 line, then a white panel (oval foot) left blank for the date stamp / inkjet coder
        o.append(TAG.text("A PROPER PUB ALE", 2.3, CX, dt["top"] - 1.3, track=0.4, fill=NAVY)[0])
        o.append(f'<clipPath id="foot"><rect x="0" y="{dt["top"]}" width="{W}" height="20"/></clipPath>'
                 f'<g clip-path="url(#foot)"><path fill="{build.WHITE}" d="{se(3.7)}"/><path {kl} d="{se(3.7)}"/>'
                 f'<path stroke="{NAVY}" stroke-width="0.64" d="M0,{dt["top"]}H{W}" clip-path="url(#inner)"/></g>')
        for txt, y in (("NSX / PROD:", dt["mid"] - 1.1), ("HSD / EXP:", dt["mid"] + 2.2)):
            o.append(TAG.text(txt, 1.25, CX - 2.6, y, anchor="end", track=0.12, fill=NAVY)[0])
    else:   # tagline: A PROPER / PUB ALE with red dashes
        t, w = TAG.text("A PROPER", 2.7, CX, 78.6, track=0.45, fill=NAVY); o.append(t)
        for sg in (-1, 1):
            o.append(f'<path stroke="{RED}" stroke-width="0.5" d="M{CX + sg * (w / 2 + 2.6):.2f},77.25h{sg * 6.0}"/>')
        o.append(TAG.text("PUB ALE", 2.7, CX, 82.1, track=0.45, fill=NAVY)[0])

    o.append(badge)
    return build.SVG + "".join(o) + "</svg>"

if __name__ == "__main__":
    files = []
    for opt in map(int, sys.argv[1:] or (3, 4, 5, 6)):
        f = OUT / f"UJ-Geordie-Brown-Ale-Label-Option{opt}-RefMatch-{build.SIZE}.svg"
        f.write_text(label(opt), encoding="utf-8")
        files.append(f)
    asyncio.run(export(files))
    print("\n".join(map(str, files)))
