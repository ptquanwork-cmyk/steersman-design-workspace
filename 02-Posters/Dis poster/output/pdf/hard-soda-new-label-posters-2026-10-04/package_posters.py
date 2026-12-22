from pathlib import Path
import hashlib, json, zipfile
ROOT=Path(__file__).resolve().parent
files=sorted((ROOT/'PNG').glob('*.png'))+sorted((ROOT/'PDF').glob('*.pdf'))
assert len(files)==8
files += [ROOT/'Preview-4-Posters.png',ROOT/'README.txt',ROOT/'PROMPTS.json',ROOT/'VALIDATION.json']
hashes={str(p.relative_to(ROOT)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
hash_file=ROOT/'SHA256.json'
hash_file.write_text(json.dumps(hashes,indent=2),encoding='utf-8')
files.append(hash_file)
archive=ROOT/'Steersman-4-Hard-Soda-Posters-PNG-PDF.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for p in files:
        z.write(p,str(p.relative_to(ROOT)))
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    for name, expected in hashes.items():
        h=hashlib.sha256()
        with z.open(name) as stream:
            for block in iter(lambda:stream.read(1024*1024),b''):
                h.update(block)
        assert h.hexdigest()==expected, name
    print(json.dumps({'archive':str(archive),'entry_count':len(z.namelist()),'bytes':archive.stat().st_size,'png_count':4,'pdf_count':4,'crc_and_hashes':'passed'},indent=2))
