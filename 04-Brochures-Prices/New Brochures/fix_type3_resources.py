"""Remove the self-referencing /Resources that rewrite_images() injected into Chrome's Type3 fonts.
Acrobat can't extract such fonts ("Cannot extract the embedded font T3Font_N") and draws dots."""
import sys
from pathlib import Path
import fitz

def fix(src, dst):
    doc = fitz.open(src)
    before_text = [p.get_text() for p in doc]
    before_links = [[l.get('uri') for l in p.get_links()] for p in doc]
    before_px = [p.get_pixmap(dpi=200).samples for p in doc]
    fixed = 0
    for x in range(1, doc.xref_length()):
        if doc.xref_get_key(x, 'Subtype')[1] == '/Type3' and doc.xref_get_key(x, 'Resources')[0] != 'null':
            # glyph procs are pure paths and need no resources: drop the key entirely, like Chrome's original
            doc.update_object(x, doc.xref_object(x, compressed=True).replace(doc.xref_get_key(x, 'Resources')[1], '', 1).replace('/Resources', '', 1))
            fixed += 1
    doc.save(dst, garbage=1, deflate=True)
    out = fitz.open(dst)
    assert all('/Resources' not in out.xref_object(x, compressed=True)
               for x in range(1, out.xref_length()) if out.xref_get_key(x, 'Subtype')[1] == '/Type3')
    assert [p.get_text() for p in out] == before_text
    assert [[l.get('uri') for l in p.get_links()] for p in out] == before_links
    assert [p.get_pixmap(dpi=200).samples for p in out] == before_px, 'render changed'
    return fixed

if __name__ == '__main__':
    out_dir = Path(sys.argv[1])
    for s in sys.argv[2:]:
        print(fix(s, str(out_dir / Path(s).name)), 'Type3 fonts fixed ->', Path(s).name)
