"""v7: new Country BBQ logo, Panoma Tower address, 139,000d price. Edits the v6 sources in place of a rebuild."""
import xml.etree.ElementTree as ET
from pathlib import Path

from revise_country_brand import tag, uri, outline_text
from build_country_feedback_v6 import lettering, ORANGE, PAPER

ROOT = Path(__file__).resolve().parent
V6 = ROOT / 'output' / 'Country-BBQ-feedback-v6'
OUT = ROOT / 'output' / 'Country-BBQ-v7-Panoma'
OUT.mkdir(exist_ok=True)
LOGO = uri(ROOT / 'output' / 'assets' / 'country-brand' / 'country-bbq-logo-2026.svg', 'image/svg+xml')
FILES = ['A5-v6-source', '1080x1350-v6-source', 'A5-v6-bleed-source', 'A5-v6-photography']
LINE1, LINE2 = 'P10110 PANOMA TOWER 1', 'NGŨ HÀNH SƠN'


def swap(parent, old, new):
    at = list(parent).index(old)
    parent.remove(old)
    parent.insert(at, new)


def revise(root):
    parent_of = {c: p for p in root.iter() for c in p}
    for image in root.iter(tag('image')):
        if image.get('x') == '126' and image.get('y') == '78':  # old logo inside the dark frame
            image.attrib.pop('clip-path', None)
            image.set('href', LOGO)
            image.set('preserveAspectRatio', 'xMidYMid meet')
    for e in list(root.iter()):
        label = e.get('aria-label')
        if label == '129,000₫':
            y = float(e.get('transform').split()[1].rstrip(')'))
            width = outline_text('139,000₫', 'bold', 102, 0, 548)[1]  # centred on badge x=2052
            swap(parent_of[e], e, lettering('139,000₫', 2052 - width/2, y, 'bold', 102, e.get('fill'), 548))
        elif label == '234':
            y = float(e.get('transform').split()[1].rstrip(')'))
            swap(parent_of[e], e, lettering(LINE1, 1425, y, 'display', 96, ORANGE, 960))
        elif label == 'TRAN BACH DANG':
            y = float(e.get('transform').split()[1].rstrip(')'))
            swap(parent_of[e], e, lettering(LINE2, 1425, y, 'bold', 63, PAPER, 960, 1))
    return root


def print_safe(root):
    """Print shop (Tkhoa) warned the footer would be trimmed: was 1.9 mm from A5 trim, logo frame 1.5 mm.
    Footer moves up 65u (~3.9 mm) -> 5.8 mm margin; logo frame shrinks to 304u at y=96 -> 3.8 mm."""
    kids = list(root)
    start = next(i for i, e in enumerate(kids) if e.tag == tag('rect') and e.get('y') == '3285')
    footer = ET.Element(tag('g'), {'transform': 'translate(0 -65)', 'data-section': 'footer-print-safe'})
    texts = []
    for e in kids[start:]:
        root.remove(e)
        if e.get('data-font'):  # PDF export reads each text group's own translate, so bake the shift in
            x, y = map(float, e.get('transform')[10:-1].split())
            e.set('transform', f'translate({x:.4f} {y - 65:.4f})')
            texts.append(e)
        else:
            footer.append(e)
    root.append(footer)
    root.extend(texts)
    for e in root:
        if e.tag == tag('rect') and e.get('x') == '106' and e.get('y') == '58':
            e.attrib.update(x='120', y='96', width='304', height='304', rx='48')
        elif e.tag == tag('image') and e.get('x') == '126' and e.get('y') == '78':
            e.attrib.update(x='140', y='116', width='264', height='264')


for name in FILES:
    src = V6 / f'Country-BBQ-x-Steersman_{name}.svg'
    root = revise(ET.parse(src).getroot())
    if name.startswith('A5'):
        print_safe(root)
    labels = [e.get('aria-label') for e in root.iter() if e.get('aria-label')]
    assert '129,000₫' not in labels and '234' not in labels and 'TRAN BACH DANG' not in labels
    if 'photography' not in name:
        assert labels.count('139,000₫') == labels.count(LINE1) == labels.count(LINE2) == 1
    ET.ElementTree(root).write(OUT / src.name.replace('-v6', '-v7'), encoding='utf-8', xml_declaration=True)
print(OUT)
