# Cut the DJs out of the bar photos -> assets/cut-<key>.png (RGBA, original pixels, bust crop).
# Run once with Python 3.12 (rembg): py -3.12 prep.py [model]
import os, sys
from PIL import Image
from rembg import remove, new_session

A = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets')
MODEL = sys.argv[1] if len(sys.argv) > 1 else 'u2net_human_seg'
# key: (photo, crop box in native px) - crop = head to just above the decks; the name tag hides the cut
# erase: boxes (in crop px) where the model kept deck/lanyard bits
JOBS = {'claszy': ('claszy-dec-b.jpg', (450, 330, 1179, 1110), [(0, 690, 220, 780)]),
        'souto':  ('souto-dec.jpg',    (300, 560, 1100, 1480), [])}

s = new_session(MODEL)
for k, (f, box, erase) in JOBS.items():
    im = Image.open(os.path.join(A, f)).convert('RGB').crop(box)
    out = remove(im, session=s, post_process_mask=True)
    for e in erase: out.paste((0, 0, 0, 0), e)
    out.save(os.path.join(A, f'cut-{k}.png'))
    print('ok', k, im.size)
