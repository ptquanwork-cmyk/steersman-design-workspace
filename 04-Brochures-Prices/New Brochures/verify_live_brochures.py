"""Verify production aliases serve the expected regional data and new cans."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from urllib.request import urlopen


ROOT = Path(__file__).resolve().parent
SITES = {
    "steersman-brochure-saigon-prices": "https://steersman-brochure-sg.vercel.app",
    "steersman-brochure-central-prices": "https://brochure-central.vercel.app",
    "steersman-brochure-northern-prices": "https://brochure-northern-prices.vercel.app",
}
FLAVORS = ("peach", "tropical-punch", "mango", "pink-guava")


def fetch(url: str) -> bytes:
    with urlopen(url, timeout=30) as response:
        assert response.status == 200, (url, response.status)
        return response.read()


def check() -> None:
    for directory, base_url in SITES.items():
        site = ROOT / directory
        live_html = fetch(base_url + "/").decode("utf-8").replace("\r\n", "\n")
        local_html = (site / "index.html").read_text(encoding="utf-8")
        assert live_html == local_html, (base_url, "HTML differs")
        live_content = json.loads(fetch(base_url + "/content.json"))
        local_content = json.loads((site / "content.json").read_text(encoding="utf-8"))
        assert live_content == local_content, (base_url, "price content differs")
        for flavor in FLAVORS:
            name = f"hard-soda-{flavor}.png"
            path = f"/assets/products/web/{name}"
            live_hash = hashlib.sha256(fetch(base_url + path)).hexdigest()
            local_hash = hashlib.sha256((site / path.lstrip("/")).read_bytes()).hexdigest()
            assert live_hash == local_hash, (base_url, name, "image differs")
        print(f"LIVE OK: {base_url}")


if __name__ == "__main__":
    check()
