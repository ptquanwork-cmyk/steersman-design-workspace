"""py -3.12 up.py urls.txt : one upload URL per line -> paired with not-yet-uploaded canva/L files (sorted); mediaIds merged into canva/uploads.json"""
import json, sys, urllib.request
from pathlib import Path
H = Path(__file__).parent; U = H / "canva/uploads.json"
done = json.loads(U.read_text())
todo = [p.name for p in sorted((H / "canva/L").glob("*.png")) if p.name not in done]
for f, url in zip(todo, [u for u in Path(sys.argv[1]).read_text().split() if u.startswith("http")]):
    req = urllib.request.Request(url, data=(H / "canva/L" / f).read_bytes(), method="POST", headers={"Content-Type": "application/octet-stream"})
    done[f] = json.loads(urllib.request.urlopen(req).read())["mediaId"]
    U.write_text(json.dumps(done, indent=1))
print(len(done), "uploaded,", len(todo) - min(len(todo), len(done)), "left")
