import fitz
from pathlib import Path

source = Path("Package to understand Steerman/Soda Label 12 Jun  2026 (ABV Update).pdf")
output = Path("tmp/pdfs/soda-labels")
output.mkdir(parents=True, exist_ok=True)

with fitz.open(source) as document:
    for index, page in enumerate(document):
        page.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False).save(output / f"label-{index + 1}.png")
