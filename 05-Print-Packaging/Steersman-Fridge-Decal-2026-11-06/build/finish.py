# Dat TrimBox/BleedBox cho PDF in, kiem tra kich thuoc, dong goi zip tung ban.
import fitz, glob, os, re, zipfile
from pathlib import Path

R = Path(__file__).resolve().parent.parent
os.chdir(R)
pt = 72 / 25.4
BL = 10
for folder in ('A-The-Helm', 'B-The-Crew', 'A-The-Helm-v2'):
    for f in sorted(glob.glob(f'{folder}/*.pdf')):
        w, h = map(int, re.search(r'_(\d+)x(\d+)\.pdf', f).groups())
        d = fitz.open(f)
        p = d[0]
        m = p.mediabox
        assert abs(m.width / pt - w - 2 * BL) < 1 and abs(m.height / pt - h - 2 * BL) < 1, f
        p.set_bleedbox(m)
        p.set_trimbox(fitz.Rect(BL * pt, BL * pt, m.width - BL * pt, m.height - BL * pt))
        d.save(f + '.tmp', garbage=3, deflate=True)
        d.close()
        os.replace(f + '.tmp', f)
        t = fitz.open(f)[0].trimbox
        assert abs(t.width / pt - w) < .6 and abs(t.height / pt - h) < .6, (f, t)
        print(f, 'trim', round(t.width / pt), round(t.height / pt))
    with zipfile.ZipFile(f'{folder}-Print-Pack.zip', 'w', zipfile.ZIP_DEFLATED) as z:
        for f in sorted(glob.glob(f'{folder}/*')):
            z.write(f)
        z.write('README-IN-AN.txt')
