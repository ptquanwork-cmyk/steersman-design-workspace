"""Apply the restaurant's three requested revisions without rebuilding the art."""
import copy
import json
import xml.etree.ElementTree as ET
from pathlib import Path

from revise_country_brand import outline_text, tag

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'output' / 'Country-BBQ-feedback-v6'
OUT.mkdir(exist_ok=True)
TEMPLATE = ROOT / 'output' / 'Country-BBQ-x-Steersman_A4-brand-v5-source.svg'
INK, PAPER, ORANGE = '#211C19', '#F5EBDD', '#CB6015'


def lettering(label, x, y, font, size, fill, width, tracking=0, anchor='start'):
    commands, actual = outline_text(label, font, size, tracking, width)
    if anchor == 'end':
        x -= actual
    element = ET.Element(tag('g'), {
        'transform': f'translate({x:.4f} {y:.4f})', 'fill': fill,
        'aria-label': label, 'data-font': font,
    })
    ET.SubElement(element, tag('path'), {'d': commands})
    return element


def revised():
    root = ET.parse(TEMPLATE).getroot()
    parent_of = {child: parent for parent in root.iter() for child in parent}
    changes = {
        'COUNTRY BBQ EXCLUSIVE': (655, 358, 'bold', 60, PAPER, 1740, 5),
        'CRAFT BEER × TEXAS-STYLE BBQ': (132, 622, 'bold', 58, ORANGE, 1610, 5),
    }
    for element in list(root.iter()):
        label = element.get('aria-label')
        if label in changes:
            parent = parent_of[element]
            at = list(parent).index(element)
            parent.remove(element)
            parent.insert(at, lettering(label, *changes[label]))
        elif label in ('CHOOSE YOUR POUR.', 'PAIR IT WITH YOUR BBQ'):
            parent_of[element].remove(element)
    for element in root.findall(tag('image')):
        if element.get('x') == '650':
            element.attrib.update(x='625', y='120', width='1785', height='135')
    divider = next(e for e in root if e.get('d') == 'M135 3268 H2416')
    root.remove(divider)
    return root


def footer(root, top):
    ET.SubElement(root, tag('rect'), {'x': '0', 'y': str(top), 'width': '2551',
                                   'height': '420', 'fill': INK})
    ET.SubElement(root, tag('path'), {'d': f'M135 {top} H2416', 'stroke': '#D2B38A',
                                   'stroke-width': '3', 'opacity': '.35'})
    ET.SubElement(root, tag('path'), {'d': f'M1276 {top+60} V{top+246}',
                                   'stroke': ORANGE, 'stroke-width': '3', 'opacity': '.7'})
    root.append(lettering('CHOOSE YOUR POUR.', 135, top+133, 'display', 63, PAPER, 1050))
    root.append(lettering('PAIR IT WITH YOUR BBQ', 135, top+232, 'bold', 43, '#E69A5E', 1050, 2))
    root.append(lettering('234', 1425, top+133, 'display', 96, ORANGE, 950))
    root.append(lettering('TRAN BACH DANG', 1425, top+232, 'bold', 63, PAPER, 950, 1))


def write(root, name):
    ET.ElementTree(root).write(OUT / name, encoding='utf-8', xml_declaration=True)


def main():
    a5 = revised()
    footer(a5, 3285)
    # Slight A4/A5 aspect-ratio difference is handled by the viewBox, not stretching.
    view_height = 2481 * 2480 / 1748
    origin_y = (3579 - view_height) / 2
    a5.attrib.update(width='1748', height='2480', viewBox=f'35 {origin_y} 2481 {view_height}')
    write(a5, 'Country-BBQ-x-Steersman_A5-v6-source.svg')

    social = revised()
    children = list(social)
    body = ET.Element(tag('g'), {'data-section': 'social-body'})
    # Uniformly reduce the body to fit 4:5; header and footer retain readable sizes.
    factor = (2830 - 430) / (3268 - 430)
    body.set('transform', f'translate({2551*(1-factor)/2} {430*(1-factor)}) scale({factor})')
    for element in children:
        # The main composition begins at the first eyebrow line.
        if element.get('aria-label') == 'CRAFT BEER × TEXAS-STYLE BBQ':
            start = children.index(element)
            break
    for element in children[start:]:
        social.remove(element)
        body.append(element)
    social.append(body)
    # Extend the lower charcoal area across the full width of the wider format.
    lower = ET.Element(tag('path'), {'d': 'M0 2440 C540 2390 960 2520 1390 2440 C1882 2365 2180 2445 2551 2490 V3189 H0 Z', 'fill': INK})
    social.insert(list(social).index(body), lower)
    footer(social, 2830)
    social.attrib.update(width='1080', height='1350', viewBox='35 35 2481 3101.25')
    write(social, 'Country-BBQ-x-Steersman_1080x1350-v6-source.svg')

    # Native print bleed extends 3 mm beyond the A5 trim on all sides.
    bleed = copy.deepcopy(a5)
    units_per_mm = 2481 / 148
    bx, by = 35 - 3*units_per_mm, origin_y - 3*units_per_mm
    bw, bh = 154*units_per_mm, 216*units_per_mm
    bleed.attrib.update(width='1819', height='2551', viewBox=f'{bx} {by} {bw} {bh}')
    for index, (y, height, fill) in enumerate([(by, bh, PAPER), (by, 500-by, INK), (2700, by+bh-2700, INK)]):
        bleed.insert(index, ET.Element(tag('rect'), {'x':str(bx), 'y':str(y),
            'width':str(bw), 'height':str(height), 'fill':fill}))
    write(bleed, 'Country-BBQ-x-Steersman_A5-v6-bleed-source.svg')
    photos = copy.deepcopy(bleed)
    for parent in list(photos.iter()):
        for child in list(parent):
            if child.get('data-font'):
                parent.remove(child)
    write(photos, 'Country-BBQ-x-Steersman_A5-v6-photography.svg')

    for design in (a5, social):
        labels = [e.get('aria-label') for e in design.iter() if e.get('aria-label')]
        assert labels.count('234') == labels.count('TRAN BACH DANG') == 1
        assert labels.count('129,000₫') == 1
        assert labels.count('CHOOSE YOUR POUR.') == 1
        assert not list(design.iter(tag('text')))
    manifest = {
        'feedback': ['Enlarge upper supporting text', 'CTA left, prominent address 234 Tran Bach Dang right', 'PNG 1080x1350 and PNG A5'],
        'header_sizes_before_after': {'COUNTRY BBQ EXCLUSIVE': [33,60], 'CRAFT BEER × TEXAS-STYLE BBQ': [34,58]},
        'fonts': {'display':'Kairos Pro Bold', 'information':'SVN-Gotham Book / Bold', 'currency_only':'Commissioner Bold (brand fonts lack U+20AB)'},
        'formats': {'social':[1080,1350], 'A5':[1748,2480,300], 'A5_trim_mm':[148,210], 'A5_bleed_mm':3},
        'preserved':'Original logos, three approved bottle retouches, published Country BBQ dishes, colors and 129,000 VND price',
        'photography_limit':'Existing 600px dishes and 1024x1536 retouched bottles retained; 300-DPI export does not restore missing source detail.',
        'font_license':'Country BBQ should confirm its existing commercial Kairos/Gotham licenses. Only outlines are delivered.',
    }
    (OUT / 'production-notes.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
    print(OUT)


if __name__ == '__main__':
    main()
