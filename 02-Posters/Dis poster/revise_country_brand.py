"""Apply Country BBQ's supplied brand references to the approved A4 layout."""
from __future__ import annotations

import base64
import copy
import json
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'tmp' / 'font-tools'))
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

SVG = 'http://www.w3.org/2000/svg'
XLINK = 'http://www.w3.org/1999/xlink'
ET.register_namespace('', SVG)
ET.register_namespace('xlink', XLINK)

OUT = ROOT / 'output'
ASSETS = OUT / 'assets'
FULLER_FOOD = '--fuller-food' in sys.argv
PREFIX = 'Country-BBQ-x-Steersman_A4-brand-v5' if FULLER_FOOD else 'Country-BBQ-x-Steersman_A4-brand-v4'
PALETTE = {
    'texas_orange': '#CB6015', 'charcoal': '#211C19', 'warm_ivory': '#F5EBDD',
    'bbq_brown': '#6B321A', 'texas_sand': '#D2B38A', 'light_orange': '#E69A5E',
    'light_text': '#FFF9F2',
}

def tag(name: str) -> str:
    return f'{{{SVG}}}{name}'

def uri(file: Path, mime: str = 'image/png') -> str:
    return f'data:{mime};base64,' + base64.b64encode(file.read_bytes()).decode('ascii')

FONTS = {
    'display': TTFont(ASSETS / 'fonts' / 'kairos' / 'Kairos-Pro-Bold-Exfonteaff.otf'),
    'regular': TTFont(ASSETS / 'fonts' / 'SVN-Gotham-Regular.otf'),
    'bold': TTFont(ASSETS / 'fonts' / 'SVN-Gotham-Bold.otf'),
    'symbol': TTFont(ASSETS / 'fonts' / 'Commissioner-Bold.ttf'),
}

def outline_text(text: str, font_key: str, size: float, tracking: float,
                 max_width: float) -> tuple[str, float]:
    glyph_specs = []
    advance = 0.0
    for character in text:
        font = FONTS[font_key]
        cmap = font.getBestCmap()
        if ord(character) not in cmap:
            font = FONTS['symbol']
            cmap = font.getBestCmap()
        if ord(character) not in cmap:
            raise ValueError(f'Missing glyph: {character!r}')
        name = cmap[ord(character)]
        scale = size / font['head'].unitsPerEm
        glyph_specs.append((font, name, scale, advance))
        advance += font['hmtx'].metrics[name][0] * scale + tracking
    width = advance - tracking if text else 0
    fit = min(1.0, max_width / width) if width else 1.0
    commands = []
    for font, name, scale, x in glyph_specs:
        glyphs = font.getGlyphSet()
        pen = SVGPathPen(glyphs)
        glyphs[name].draw(TransformPen(pen, (scale * fit, 0, 0, -scale * fit, x * fit, 0)))
        commands.append(pen.getCommands())
    return ' '.join(commands), width * fit

def food_group(source: Path, contour: str, x: float, y: float,
               scale: float, id_name: str, bounds: tuple[int, int], angle: float = 0):
    group = ET.Element(tag('g'), {'transform': f'translate({x} {y}) scale({scale}) rotate({angle} 300 280)'})
    defs = ET.SubElement(group, tag('defs'))
    clip = ET.SubElement(defs, tag('clipPath'), {'id': id_name})
    ET.SubElement(clip, tag('path'), {'d': contour})
    ET.SubElement(group, tag('image'), {
        'width': str(bounds[0]), 'height': str(bounds[1]),
        f'{{{XLINK}}}href': uri(source, 'image/webp' if source.suffix == '.webp' else 'image/png'),
        'clip-path': f'url(#{id_name})',
    })
    return group

def main():
    original = OUT / 'Country-BBQ-x-Steersman-table-stand_A4-source.svg'
    root = ET.parse(original).getroot()
    defs = root.find(tag('defs'))
    for style in list(defs.findall(tag('style'))):
        defs.remove(style)

    replacements = {
        '#FFF9EE': '#F5EBDD', '#F1DFC1': '#F5EBDD',
        '#14100E': '#211C19', '#090807': '#211C19', '#17110E': '#211C19',
        '#15110E': '#211C19', '#1C1511': '#211C19', '#211A16': '#211C19',
        '#160C08': '#211C19',
        '#EF5A18': '#CB6015', '#F06A24': '#CB6015', '#D84A17': '#CB6015',
        '#E75218': '#CB6015', '#F36B23': '#CB6015', '#FF8A3C': '#E69A5E',
        '#FF7B2C': '#CB6015', '#D94312': '#CB6015', '#DE4A17': '#CB6015',
        '#FF7430': '#E69A5E', '#FFB35D': '#E69A5E', '#F27028': '#CB6015',
        '#E65318': '#CB6015', '#F6E6C8': '#F5EBDD', '#F2DCC0': '#F5EBDD',
        '#FFF2D5': '#F5EBDD', '#FFF4DA': '#F5EBDD', '#FFF2D4': '#F5EBDD',
        '#F1DDC2': '#D2B38A', '#DCCDB6': '#D2B38A',
        '#F4C632': '#CB6015', '#65C953': '#CB6015', '#7CDB65': '#E69A5E',
        '#EF8750': '#CB6015',
    }
    for element in root.iter():
        for key, value in list(element.attrib.items()):
            if value.upper() in replacements:
                element.set(key, replacements[value.upper()])

    # Replace only the 3 product image assets, retaining the approved positions.
    bottle_map = {
        '-70': 'flying-bees-retouched-v4.png',
        '1540': 'dark-horse-retouched-v4.png',
        '641': 'hoppy-monster-retouched-v4.png',
    }
    for element in root.iter(tag('image')):
        if element.get('x') in bottle_map:
            element.set(f'{{{XLINK}}}href', uri(ASSETS / bottle_map[element.get('x')]))

    # All food pixels come from Country BBQ's clean official menu photographs.
    # SVG contours provide non-destructive native clipping, no food generation.
    props = next(e for e in root.findall(tag('image')) if e.get('y') == '415')
    idx = list(root).index(props)
    root.remove(props)
    family = (
        'M0 353 L18 321 L32 255 L51 213 L69 194 L67 177 L91 149 '
        'L116 168 L228 165 L241 130 L253 126 L271 124 L278 119 '
        'L293 119 L301 129 L311 124 L321 137 L337 149 L374 150 '
        'L410 151 L461 149 L492 157 L480 179 L495 195 L511 239 '
        'L523 269 L539 278 L550 313 L550 329 L581 341 L599 350 '
        'L591 365 L571 383 L545 397 L534 408 L82 406 L33 400 L20 387 Z'
    )
    austin = (
        'M7 376 L20 319 L35 242 L48 200 L61 173 L114 178 L169 168 '
        'L188 143 L202 141 L213 153 L204 177 L240 181 L253 163 '
        'L274 151 L296 156 L308 150 L332 158 L356 162 L377 150 '
        'L401 156 L419 176 L450 174 L489 170 L518 162 L534 156 '
        'L536 191 L551 215 L565 239 L558 268 L567 289 L569 319 '
        'L576 355 L590 368 L581 391 L557 410 L542 416 L49 416 '
        'L28 410 L16 398 Z'
    )
    # Native composition recreates the two-corner frame using their own dishes.
    left = food_group(ASSETS / 'country-brand' / 'official-family-platter.png',
                      family, -210, 2470, 1.9, 'country-family-crop', (600, 600), 15)
    right = food_group(ASSETS / 'country-brand' / 'official-austin-platter.png',
                       austin, 1630, 2300, 1.8, 'country-austin-crop', (600, 600), -16)
    if FULLER_FOOD:
        # Overlapping, less cropped original platters fill the lower frame.
        # The bottle hero remains above these photographs in the stacking order.
        left.set('transform', 'translate(-100 2290) scale(2.35) rotate(10 300 280)')
        right.set('transform', 'translate(1250 2220) scale(2.2) rotate(-10 300 280)')
    root.insert(idx, left)
    root.insert(idx + 1, right)

    # A charcoal scrim under the bottom CTA gives the real dishes clear contrast.
    cta = next(e for e in root.findall(tag('path')) if e.get('d', '').startswith('M135 3268'))
    scrim_defs = ET.SubElement(defs, tag('linearGradient'), {
        'id': 'ctaShade', 'x1': '0', 'y1': '0', 'x2': '0', 'y2': '1',
    })
    for offset, opacity in [('0', '0'), ('.33', '.70'), ('1', '.98')]:
        ET.SubElement(scrim_defs, tag('stop'), {
            'offset': offset, 'stop-color': '#211C19', 'stop-opacity': opacity,
        })
    root.insert(list(root).index(cta), ET.Element(tag('rect'), {
        'x': '0', 'y': '3210', 'width': '2551', 'height': '369', 'fill': 'url(#ctaShade)',
    }))

    # Preserve exact wording and baseline positions, convert fonts to paths.
    ancestors = {child: parent for parent in root.iter() for child in parent}
    for parent in list(root.iter()):
        cursor = parent
        inherited_anchor = 'start'
        while cursor is not None:
            if cursor.get('text-anchor'):
                inherited_anchor = cursor.get('text-anchor')
                break
            cursor = ancestors.get(cursor)
        for element in list(parent):
            if element.tag != tag('text'):
                continue
            text = ''.join(element.itertext())
            classes = element.get('class', '')
            key = 'display' if 'display' in classes else ('bold' if 'bold' in classes else 'regular')
            if '129,000' in text:
                key = 'bold'  # Pricing uses the brand body typeface, per the guide.
            size = float(element.get('font-size', '32'))
            tracking = float(element.get('letter-spacing', '0'))
            max_width = 2280.0
            if text == 'FIRE MEETS':
                max_width = 1450
            elif text == 'CRAFT.':
                max_width = 1250
            elif text in ('EACH BOTTLE', '129,000₫'):
                max_width = 548
            elif text == 'SERVED COLD':
                max_width = 290
            elif text in ('FLYING BEES', 'HOPPY MONSTER', 'DARK HORSE'):
                max_width = 600
                if FULLER_FOOD:
                    size = 58  # Keep original Kairos glyph proportions; no horizontal squashing.
            elif text in ('HONEY ALE', 'SESSION IPA', 'BROWN ALE') or ' • ' in text:
                max_width = 600
            commands, width = outline_text(text, key, size, tracking, max_width)
            x = float(element.get('x', '0'))
            y = float(element.get('y', '0'))
            anchor = element.get('text-anchor', inherited_anchor)
            if anchor == 'middle':
                x -= width / 2
            group = ET.Element(tag('g'), {
                'transform': f'translate({x:.4f} {y:.4f})',
                'fill': element.get('fill', '#211C19'),
                'aria-label': text, 'data-font': key,
            })
            ET.SubElement(group, tag('path'), {'d': commands})
            parent.insert(list(parent).index(element), group)
            parent.remove(element)

    # The supplied logo is retained unchanged, along with the Steersman mark.
    source = OUT / f'{PREFIX}-source.svg'
    ET.ElementTree(root).write(source, encoding='utf-8', xml_declaration=True)
    photos = copy.deepcopy(root)
    for parent in list(photos.iter()):
        for element in list(parent):
            if element.get('data-font'):
                parent.remove(element)
    ET.ElementTree(photos).write(OUT / f'{PREFIX}-photography.svg', encoding='utf-8', xml_declaration=True)
    typography = ET.Element(tag('svg'), {'width': '2551', 'height': '3579', 'viewBox': '0 0 2551 3579'})
    for element in root.iter(tag('g')):
        if element.get('data-font'):
            typography.append(copy.deepcopy(element))
    ET.ElementTree(typography).write(OUT / f'{PREFIX}-typography.svg', encoding='utf-8', xml_declaration=True)

    manifest = {
        'format': 'A4 portrait, 210 x 297 mm trim, 3 mm bleed',
        'palette': PALETTE,
        'fonts': {'headline': 'Kairos Pro Bold', 'body': 'SVN-Gotham Book / Bold',
                  'currency_symbol_only': 'Commissioner Bold: missing U+20AB in both supplied brand font families'},
        'font_sources': [
            'https://exfont.com/kairos-pro-bold.font',
            'https://hyra.network/id/media-kit',
            'https://www.myfonts.com/collections/kairos-font-monotype-imaging/',
        ],
        'font_license_note': 'Downloaded font files do not confer a commercial license. Country BBQ should use its existing Kairos/Gotham licenses or supplied licensed files for production. No font software is embedded in the exported SVG/PDF; text is outlined.',
        'food_sources': [
            'https://pcuisine.com/wp-content/uploads/2026/01/04.-Family-Platter-1700gr.webp',
            'https://pcuisine.com/wp-content/uploads/2026/01/03.-Austin-Platter-1200gr.webp',
        ],
        'food_treatment': 'Original clean official menu pixels clipped and rotated with native SVG paths. No AI-generated food, no texture hallucination.',
        'food_resolution_note': 'Official menu photos are 600x600 px, around 128-136 effective DPI in v5 (158-167 in v4). PDF typography is vector and canvas is 300 DPI. Canvas DPI does not add original photographic detail; full 300-DPI food photography requires larger originals.',
        'products': 'AI assisted retouch of original 3 bottle references; Dark Horse ABV corrected to original 5.5%. Main labels visually checked.',
        'layout': 'Approved previous A4 geometry, product scale/angles, copy, 129,000 VND per bottle and partner logos preserved.',
        'refinement': 'v5 brings the two actual platters inward, increases coverage and reduces their rotation. Brand font outlines are scaled uniformly, never distorted horizontally.',
    }
    (OUT / f'{PREFIX}-asset-notes.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
    print(source)

if __name__ == '__main__':
    main()
