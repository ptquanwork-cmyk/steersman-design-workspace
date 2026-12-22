"""Check the three deployable static brochures and the Northern price schedule."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parent
SITES = (
    ROOT / "steersman-brochure-saigon-prices",
    ROOT / "steersman-brochure-central-prices",
    ROOT / "steersman-brochure-northern-prices",
)
EXPECTED_NORTHERN = {
    "flying-bees-honey-ale": (46_000, 1_900_000),
    "dark-horse-brown-ale": (46_000, 1_900_000),
    "hoppy-monster-session-ipa": (49_000, 2_100_000),
    "space-pirate-lager": (49_000, 2_100_000),
    "peach-hard-soda": (39_000, 1_750_000),
    "tropical-punch-hard-soda": (41_000, 1_800_000),
    "mango-hard-soda": (36_000, 1_600_000),
    "pink-guava-hard-soda": (39_000, 1_750_000),
}
FLAVORS = ("peach", "tropical-punch", "mango", "pink-guava")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check() -> None:
    shared_code = set()
    shared_images: dict[str, set[str]] = {flavor: set() for flavor in FLAVORS}
    for site in SITES:
        content = json.loads((site / "content.json").read_text(encoding="utf-8"))
        html = (site / "index.html").read_text(encoding="utf-8")
        assert len(content["products"]) == 8, site
        shared_code.add((sha(site / "app.js"), sha(site / "styles.css")))
        for index, product in enumerate(content["products"]):
            if site.name.endswith("northern-prices"):
                unit, keg = EXPECTED_NORTHERN[product["slug"]]
                assert product["bottleCanPrice"] == f"{unit:,} VND"
                assert product["boxOf24Price"] == f"{unit * 24:,} VND"
                assert product["kegPrice"] == f"{keg:,} VND"
                unit_name = "bottle" if product["category"] == "craft-beer" else "can"
                assert product["unitPrice"]["en"] == f"{unit:,} VND / {unit_name}"
            for field in ("bottleCanPrice", "boxOf24Price", "unitPrice", "kegPrice"):
                value = product[field]["en"] if field == "unitPrice" else product[field]
                pattern = rf'data-i18n="products\.{index}\.{field}"[^>]*>{re.escape(value)}<'
                assert re.search(pattern, html), (site, product["slug"], field)
        for flavor in FLAVORS:
            image_path = site / "assets" / "products" / "web" / f"hard-soda-{flavor}.png"
            assert html.count(f"assets/products/web/hard-soda-{flavor}.png") == 2, (site, flavor)
            with Image.open(image_path) as image:
                assert image.mode == "RGBA" and image.size == (1024, 1536)
                assert image.getpixel((0, 0))[3] < 5
            shared_images[flavor].add(sha(image_path))
        print(f"OK: {site.name}")
    assert len(shared_code) == 1, "app.js/styles.css differ across regions"
    assert all(len(hashes) == 1 for hashes in shared_images.values()), "Hard Soda assets differ across regions"
    print("Regional price, HTML fallback, code and image checks passed")


if __name__ == "__main__":
    check()
