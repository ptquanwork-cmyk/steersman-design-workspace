# DJ Night page rebuilt on a Magic-Resized copy of "Monday Flight Club" so the texts keep its Bronco font.
# Pass 1: python bronco_ops.py <Page> <pid> one '<{name: bronco_locator}>' '<[locators to delete]>'
# Pass 2: python bronco_ops.py <Page> <pid> two '<{name: locator}>' '<{locator: [w, h]}>'   (positions, after heights are known)
import json, math, sys
SRC = r'C:\Users\quanp\Downloads\CODEX WORKSPACE\Steerman\06-Social-Events\DJ Nights\Steersman-DJ-Night-Claszy-B-x-Souto-2026-12-05\source\canva\%s.json'
MEDIA = {'title': 'MAHcllheImE', 'logo': 'MAHclj0ixYM', 'claszy': 'MAHclvMTF8s', 'souto': 'MAHcliFYaYk', 'vinyl': 'MAHclh2gMOc'}
# name -> (Bronco size, box width); bar-text stays in Canva's default font (Bronco has no Vietnamese accents)
SIZES = {'Post-1080x1080': {'oval1-label': (24, 200), 'oval2-label': (24, 200), 'oval1-text': (42, 190), 'oval2-text': (42, 190),
                            'names': (60, 600), 'badge-text': (46, 120), 'venue': (76, 972), 'bar-text': (26, 972)},
         'Story-1080x1920': {'oval1-label': (28, 220), 'oval2-label': (28, 220), 'oval1-text': (50, 210), 'oval2-text': (50, 210),
                             'names': (72, 660), 'badge-text': (58, 150), 'venue': (86, 972), 'bar-text': (26, 972)}}
page, pid, mode, ids = sys.argv[1], sys.argv[2], sys.argv[3], json.loads(sys.argv[4])
D = json.load(open(SRC % page, encoding='utf-8'))
L, S = D['layers'], SIZES[page]
texts = [l for l in L if l['kind'] == 'text']
ops = []
if mode == 'one':
    ops += [dict(type='delete_element', locator_id=x) for x in json.loads(sys.argv[5])]
    ops.append(dict(type='insert_shape', page_id=pid, top=0, left=0, width=D['width'], height=D['height'], color=D['bg'],
                    path=f"M0,0 L{D['width']},0 L{D['width']},{D['height']} L0,{D['height']} Z",
                    view_box_width=D['width'], view_box_height=D['height']))
    for l in L:
        if l['kind'] == 'shape':
            o = dict(type='insert_shape', page_id=pid, top=l['top'], left=l['left'], width=l['width'], height=l['height'],
                     path=l['path'], rotation=l['rotation'], view_box_width=l['vbw'], view_box_height=l['vbh'])
            if l['name'].startswith('icon-rule'):  # Canva min shape height is 8: pad the viewBox
                h = l['height']; o.update(height=8, top=l['top'] + h / 2 - 4, view_box_height=8,
                                          path=f"M0,{4-h/2} L{l['width']},{4-h/2} L{l['width']},{4+h/2} L0,{4+h/2} Z")
            for k in ('color', 'stroke_color', 'stroke_weight'):
                if k in l: o[k] = l[k]
            ops.append(o)
        elif l['kind'] == 'image':
            ops.append(dict(type='insert_fill', page_id=pid, asset_type='image', asset_id=MEDIA[l['asset']], alt_text=l['name'],
                            **{k: round(l[k], 1) for k in ('top', 'left', 'width', 'height')}))
        elif l['name'] == 'bar-text':
            ops.append(dict(type='add_text', page_id=pid, text=l['text'], top=round(l['cy'] - 15), left=54, width=972))
    for l in texts:
        if l['name'] in ids:
            loc, (s, w) = ids[l['name']], S[l['name']]
            ops += [dict(type='replace_text', locator_id=loc, text=l['text']),
                    dict(type='format_text', locator_id=loc, formatting=dict(color=l['color'], font_size=s, text_align='center', line_height=1.0)),
                    dict(type='resize_element', locator_id=loc, width=w),
                    dict(type='layer_element', locator_id=loc, position='front')]
else:  # centre every text box on its spec (cx, cy); rotated boxes are placed by their rotated bounding box
    wh = json.loads(sys.argv[5])
    for l in texts:
        if l['name'] not in ids: continue
        loc = ids[l['name']]
        if l['name'] == 'bar-text':
            ops.append(dict(type='format_text', locator_id=loc, formatting=dict(color=l['color'], font_size=S['bar-text'][0],
                            font_weight='bold', text_align='center', line_height=1.0)))
        W, H = wh[loc]
        if l['rotation']:
            ops.append(dict(type='rotate_element', locator_id=loc, rotation=l['rotation']))
            a = math.radians(abs(l['rotation'])); W, H = W * math.cos(a) + H * math.sin(a), W * math.sin(a) + H * math.cos(a)
        ops.append(dict(type='position_element', locator_id=loc, top=round(l['cy'] - H / 2, 1), left=round(l['cx'] - W / 2, 1)))
json.dump(ops, sys.stdout, ensure_ascii=False)
