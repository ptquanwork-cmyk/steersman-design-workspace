from pathlib import Path

from PIL import Image
from pypdf import PdfReader


root = Path(__file__).resolve().parents[2]
reader = PdfReader(root / "output/pdf/steersman-a5-product-catalog.pdf")
assert len(reader.pages) == 2
for page in reader.pages:
    assert abs(float(page.mediabox.width) - 419.5276) < 0.1
    assert abs(float(page.mediabox.height) - 595.2756) < 0.1

for name in ["front", "back"]:
    with Image.open(root / f"output/imagegen/steersman-a5-catalog-{name}.png") as image:
        image.verify()
