from pathlib import Path

from reportlab.lib.pagesizes import A5
from reportlab.pdfgen.canvas import Canvas


root = Path(__file__).resolve().parents[2]
images = [
    root / "output/imagegen/steersman-a5-catalog-front.png",
    root / "output/imagegen/steersman-a5-catalog-back.png",
]
output = root / "output/pdf/steersman-a5-product-catalog.pdf"
output.parent.mkdir(parents=True, exist_ok=True)

page_width, page_height = A5
pdf = Canvas(str(output), pagesize=A5, pageCompression=1)
for image in images:
    pdf.drawImage(str(image), 0, 0, page_width, page_height, preserveAspectRatio=False, mask="auto")
    pdf.showPage()
pdf.save()
