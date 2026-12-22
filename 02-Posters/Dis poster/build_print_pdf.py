from pathlib import Path

from pypdf import PdfReader, PdfWriter
from pypdf.generic import RectangleObject
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas


ROOT = Path(__file__).resolve().parent
PNG = ROOT / "output" / "Country-BBQ-x-Steersman-table-stand_A5-bleed.png"
PDF_DIR = ROOT / "output" / "pdf"
TEMP_PDF = PDF_DIR / "_Country-BBQ-x-Steersman-table-stand_A5-temp.pdf"
FINAL_PDF = PDF_DIR / "Country-BBQ-x-Steersman-table-stand_A5-print.pdf"

PAGE_W = 154 * mm
PAGE_H = 216 * mm
BLEED = 3 * mm


def main() -> None:
    PDF_DIR.mkdir(parents=True, exist_ok=True)

    pdf = canvas.Canvas(str(TEMP_PDF), pagesize=(PAGE_W, PAGE_H), pageCompression=1)
    pdf.setTitle("Country BBQ x Steersman - A5 Table Stand Poster")
    pdf.setAuthor("Steersman Brewery")
    pdf.setSubject("A5 portrait table-stand poster with 3 mm bleed")
    pdf.drawImage(str(PNG), 0, 0, width=PAGE_W, height=PAGE_H, preserveAspectRatio=False, mask="auto")
    pdf.showPage()
    pdf.save()

    reader = PdfReader(str(TEMP_PDF))
    writer = PdfWriter()
    writer.clone_document_from_reader(reader)
    page = writer.pages[0]

    page.mediabox = RectangleObject([0, 0, PAGE_W, PAGE_H])
    page.bleedbox = RectangleObject([0, 0, PAGE_W, PAGE_H])
    page.trimbox = RectangleObject([BLEED, BLEED, PAGE_W - BLEED, PAGE_H - BLEED])
    page.cropbox = RectangleObject([0, 0, PAGE_W, PAGE_H])

    writer.add_metadata(
        {
            "/Title": "Country BBQ x Steersman - A5 Table Stand Poster",
            "/Author": "Steersman Brewery",
            "/Subject": "154 x 216 mm full-bleed artwork; A5 148 x 210 mm trim",
        }
    )

    with FINAL_PDF.open("wb") as stream:
        writer.write(stream)

    TEMP_PDF.unlink(missing_ok=True)
    print(FINAL_PDF)


if __name__ == "__main__":
    main()
