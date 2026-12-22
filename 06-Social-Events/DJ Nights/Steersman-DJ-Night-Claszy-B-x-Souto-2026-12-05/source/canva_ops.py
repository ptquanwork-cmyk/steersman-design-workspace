# canva/<Page>.json -> edit-design operations (printed as JSON) for one Canva page.
# Pass 1 (insert): shapes, images and texts back-to-front. Texts land in Canva's default font/size;
# pass 2 (fmt) styles them once their locator ids are known.
# Run: py -3.12 canva_ops.py Post-1080x1080 <page_id> insert
#      py -3.12 canva_ops.py Post-1080x1080 <page_id> fmt '<json {name: locator_id}>'
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MEDIA = {'title': 'MAHcllheImE', 'logo': 'MAHclj0ixYM', 'claszy': 'MAHclvMTF8s', 'souto': 'MAHcliFYaYk', 'vinyl': 'MAHclh2gMOc'}
page, pid, mode = sys.argv[1:4]
L = json.load(open(os.path.join(HERE, 'canva', page + '.json'), encoding='utf-8'))['layers']
ops = []
if mode == 'insert':
    for l in L:
        if l['kind'] == 'shape':
            o = dict(type='insert_shape', page_id=pid, **{k: l[k] for k in ('top', 'left', 'width', 'height', 'path', 'rotation')},
                     view_box_width=l['vbw'], view_box_height=l['vbh'])
            for k in ('color', 'stroke_color', 'stroke_weight'):
                if k in l: o[k] = l[k]
            ops.append(o)
        elif l['kind'] == 'image':
            ops.append(dict(type='insert_fill', page_id=pid, asset_type='image', asset_id=MEDIA[l['asset']], alt_text=l['name'],
                            **{k: round(l[k], 1) for k in ('top', 'left', 'width', 'height')}))
        else:
            ops.append(dict(type='add_text', page_id=pid, text=l['text'], top=l['cy'] - 20, left=l['cx'] - 100, rotation=l['rotation']))
else:
    ids = json.loads(sys.argv[4])
    for l in L:
        if l['kind'] == 'text' and l['name'] in ids:
            ops.append(dict(type='format_text', locator_id=ids[l['name']],
                            formatting=dict(color=l['color'], font_size=l['size'], font_weight='bold' if l['bold'] else 'normal',
                                            text_align='center', line_height=1.0)))
print(json.dumps(ops, ensure_ascii=False))
