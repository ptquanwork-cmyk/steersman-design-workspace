"""Create the Northern price variant and install the approved Hard Soda cutouts."""

from __future__ import annotations

import json
import re
import shutil
from pathlib import Path


ROOT = Path(__file__).resolve().parent
SHOWCASE = ROOT / "output" / "hard-soda-can-showcase" / "web-cutouts"
CENTRAL = ROOT / "steersman-brochure-central-prices"
SAIGON = ROOT / "steersman-brochure-saigon-prices"
NORTHERN = ROOT / "steersman-brochure-northern-prices"
FLAVORS = ("peach", "tropical-punch", "mango", "pink-guava")

# Product slug: (single bottle/can VND, 20 L keg VND).
NORTHERN_PRICES = {
    "flying-bees-honey-ale": (46_000, 1_900_000),
    "dark-horse-brown-ale": (46_000, 1_900_000),
    "hoppy-monster-session-ipa": (49_000, 2_100_000),
    "space-pirate-lager": (49_000, 2_100_000),
    "peach-hard-soda": (39_000, 1_750_000),
    "tropical-punch-hard-soda": (41_000, 1_800_000),
    "mango-hard-soda": (36_000, 1_600_000),
    "pink-guava-hard-soda": (39_000, 1_750_000),
}


def money(value: int) -> str:
    return f"{value:,} VND"


def install_images(site: Path) -> None:
    product_dir = site / "assets" / "products" / "web"
    product_dir.mkdir(parents=True, exist_ok=True)
    html_path = site / "index.html"
    html = html_path.read_text(encoding="utf-8")
    for flavor in FLAVORS:
        filename = f"hard-soda-{flavor}"
        shutil.copy2(SHOWCASE / f"{filename}.png", product_dir / f"{filename}.png")
        html = html.replace(f"{filename}.webp", f"{filename}.png")
    html_path.write_text(html, encoding="utf-8")


def create_northern() -> None:
    NORTHERN.mkdir(exist_ok=True)
    for filename in ("index.html", "content.json", "app.js", "styles.css", ".gitignore", ".vercelignore"):
        shutil.copy2(CENTRAL / filename, NORTHERN / filename)
    shutil.copytree(CENTRAL / "assets", NORTHERN / "assets", dirs_exist_ok=True)

    content_path = NORTHERN / "content.json"
    content = json.loads(content_path.read_text(encoding="utf-8"))
    html_path = NORTHERN / "index.html"
    html = html_path.read_text(encoding="utf-8")

    if {product["slug"] for product in content["products"]} != set(NORTHERN_PRICES):
        raise ValueError("Northern price list does not cover the site's eight products")

    for index, product in enumerate(content["products"]):
        unit, keg = NORTHERN_PRICES[product["slug"]]
        unit_name = "bottle" if product["category"] == "craft-beer" else "can"
        unit_name_vi = "chai" if unit_name == "bottle" else "lon"
        product["bottleCanPrice"] = money(unit)
        product["boxOf24Price"] = money(unit * 24)
        product["unitPrice"] = {
            "en": f"{money(unit)} / {unit_name}",
            "vi": f"{money(unit)} / {unit_name_vi}",
        }
        product["kegPrice"] = money(keg)

        for key in ("bottleCanPrice", "boxOf24Price", "unitPrice", "kegPrice"):
            value = product[key]["en"] if key == "unitPrice" else product[key]
            pattern = rf'(?P<open><[^>]+data-i18n="products\.{index}\.{key}"[^>]*>)[^<]*(?P<close></[^>]+>)'
            html, count = re.subn(pattern, lambda match: match["open"] + value + match["close"], html)
            if count != 1:
                raise ValueError(f"Expected one HTML fallback for products.{index}.{key}; found {count}")

    content_path.write_text(json.dumps(content, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    html_path.write_text(html, encoding="utf-8")


if __name__ == "__main__":
    create_northern()
    for site in (SAIGON, CENTRAL, NORTHERN):
        install_images(site)
        print(site)
