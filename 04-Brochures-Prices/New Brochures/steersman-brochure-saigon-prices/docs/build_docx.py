from __future__ import annotations

import json
import hashlib
import re
import struct
import tempfile
import uuid
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

from PIL import Image
from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
DOCS = Path(__file__).resolve().parent
CONTENT = ROOT / "content.json"
MASTERS = ROOT / "assets" / "products" / "masters"
LOGO = ROOT / "assets" / "logo" / "steersman-logomark-anchor.png"
GENERATED = DOCS / "generated"
OUTPUT = ROOT / "output" / "STEERSMAN_Brochure_Saigon_Prices.docx"

# Rebuild from the repository root:
# uv run --with python-docx --with pillow steersman-brochure/docs/build_docx.py

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
CT_NS = "http://schemas.openxmlformats.org/package/2006/content-types"
FONT_REL_TYPE = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/font"
FONT_CONTENT_TYPE = "application/vnd.openxmlformats-officedocument.obfuscatedFont"

FONT_EMBEDS = (
    {
        "family": "Bricolage Grotesque",
        "source": DOCS / "fonts/Bricolage/ttf/BricolageGrotesque-Regular.ttf",
        "part": "word/fonts/BricolageGrotesque-Regular.odttf",
    },
    {
        "family": "Bricolage Grotesque ExtraBold",
        "source": DOCS / "fonts/Bricolage/ttf/BricolageGrotesque-ExtraBold.ttf",
        "part": "word/fonts/BricolageGrotesque-ExtraBold.odttf",
    },
    {
        "family": "Commissioner",
        "source": DOCS / "fonts/Commissioner.012/fonts/static/ttfs/Commissioner-Regular.ttf",
        "part": "word/fonts/Commissioner-Regular.odttf",
    },
    {
        "family": "Commissioner SemiBold",
        "source": DOCS / "fonts/Commissioner.012/fonts/static/ttfs/Commissioner-SemiBold.ttf",
        "part": "word/fonts/Commissioner-SemiBold.odttf",
    },
)

BOLD_FAMILIES = {
    "Bricolage Grotesque": "Bricolage Grotesque ExtraBold",
    "Commissioner": "Commissioner SemiBold",
}

# narrative_proposal resolved into the named steersman_catalog override.
# A4 and tighter catalog rhythm are intentional deviations from the Letter proposal base.
TOKENS = {
    "preset": "narrative_proposal",
    "override": "steersman_catalog",
    "page": {
        "width_in": 8.2677,
        "height_in": 11.6929,
        "margins_in": {"top": 0.52, "right": 0.50, "bottom": 0.52, "left": 0.50},
        "header_in": 0.25,
        "footer_in": 0.25,
        "table_width_dxa": 10260,
        "table_indent_dxa": 100,
    },
    "typography": {
        "display": "Bricolage Grotesque",
        "body": "Commissioner",
        "body_pt": 9.4,
        "body_after_pt": 5,
        "body_line": 1.16,
        "h1": {"pt": 31, "before": 0, "after": 5},
        "h2": {"pt": 16, "before": 7, "after": 5},
        "h3": {"pt": 10, "before": 5, "after": 2},
    },
    "tables": {
        "cell_margins_dxa": {"top": 90, "bottom": 90, "start": 100, "end": 100},
    },
}

COLORS = {
    "anchor": "051C2C",
    "beacon": "FED141",
    "horizon": "003C71",
    "canvas": "F5E1A4",
    "paper": "FBFAF5",
    "muted": "64707A",
    "line": "D8DDD9",
}

PRODUCT_ASSETS = {
    "flying-bees-honey-ale": "flying-bees.png",
    "dark-horse-brown-ale": "dark-horse.png",
    "hoppy-monster-session-ipa": "hoppy-monster.png",
    "space-pirate-lager": "space-pirate.png",
    "peach-hard-soda": "hard-soda-peach.png",
    "tropical-punch-hard-soda": "hard-soda-tropical-punch.png",
    "mango-hard-soda": "hard-soda-mango.png",
    "pink-guava-hard-soda": "hard-soda-pink-guava.png",
}

PRODUCT_COLORS = {
    "flying-bees-honey-ale": "E7B91F",
    "dark-horse-brown-ale": "965A40",
    "hoppy-monster-session-ipa": "E75647",
    "space-pirate-lager": "168FB3",
    "peach-hard-soda": "F28A63",
    "tropical-punch-hard-soda": "E44970",
    "mango-hard-soda": "EAAE14",
    "pink-guava-hard-soda": "E5598E",
}


def rgb(hex_color: str) -> RGBColor:
    return RGBColor.from_string(hex_color)


def resolved_font(font: str, bold: bool | None) -> tuple[str, bool | None]:
    if bold and font in BOLD_FAMILIES:
        return BOLD_FAMILIES[font], False
    return font, bold


def set_run(run, *, font: str | None = None, size: float | None = None,
            color: str | None = None, bold: bool | None = None,
            italic: bool | None = None) -> None:
    font = font or TOKENS["typography"]["body"]
    font, bold = resolved_font(font, bold)
    run.font.name = font
    run._element.get_or_add_rPr().rFonts.set(qn("w:ascii"), font)
    run._element.rPr.rFonts.set(qn("w:hAnsi"), font)
    run._element.rPr.rFonts.set(qn("w:eastAsia"), font)
    if size is not None:
        run.font.size = Pt(size)
    if color is not None:
        run.font.color.rgb = rgb(color)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic


def set_para(paragraph, *, before: float = 0, after: float = 0,
             line: float = 1.0, align=None, keep_next: bool = False) -> None:
    fmt = paragraph.paragraph_format
    fmt.space_before = Pt(before)
    fmt.space_after = Pt(after)
    fmt.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    fmt.line_spacing = line
    if align is not None:
        paragraph.alignment = align
    fmt.keep_with_next = keep_next


def add_text(container, text: str, *, style: str | None = None,
             font: str | None = None, size: float = 9.4,
             color: str = COLORS["anchor"], bold: bool = False,
             italic: bool = False, before: float = 0, after: float = 4,
             line: float = 1.15, align=WD_ALIGN_PARAGRAPH.LEFT,
             keep_next: bool = False):
    p = container.add_paragraph(style=style)
    set_para(p, before=before, after=after, line=line, align=align, keep_next=keep_next)
    set_run(p.add_run(text), font=font, size=size, color=color, bold=bold, italic=italic)
    return p


def clear_cell(cell) -> None:
    cell.text = ""
    p = cell.paragraphs[0]
    set_para(p)


def set_cell_shading(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_margins(cell, top=90, start=100, bottom=90, end=100) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = tc_pr.find(qn("w:tcMar"))
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for edge, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        tag = tc_mar.find(qn(f"w:{edge}"))
        if tag is None:
            tag = OxmlElement(f"w:{edge}")
            tc_mar.append(tag)
        tag.set(qn("w:w"), str(value))
        tag.set(qn("w:type"), "dxa")


def set_table_borders(table, *, color: str = COLORS["line"],
                      outer: bool = False, inside_h: bool = False,
                      inside_v: bool = True) -> None:
    tbl_pr = table._tbl.tblPr
    borders = tbl_pr.find(qn("w:tblBorders"))
    if borders is None:
        borders = OxmlElement("w:tblBorders")
        tbl_pr.append(borders)
    visible = {
        "top": outer, "left": outer, "bottom": outer, "right": outer,
        "insideH": inside_h, "insideV": inside_v,
    }
    for edge, enabled in visible.items():
        node = borders.find(qn(f"w:{edge}"))
        if node is None:
            node = OxmlElement(f"w:{edge}")
            borders.append(node)
        node.set(qn("w:val"), "single" if enabled else "nil")
        if enabled:
            node.set(qn("w:sz"), "6")
            node.set(qn("w:color"), color)


def set_table_geometry(table, widths_dxa: list[int], indent_dxa: int = 100) -> None:
    total = sum(widths_dxa)
    table.autofit = False
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    tbl_pr = table._tbl.tblPr
    tbl_w = tbl_pr.find(qn("w:tblW"))
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        tbl_pr.append(tbl_w)
    tbl_w.set(qn("w:w"), str(total))
    tbl_w.set(qn("w:type"), "dxa")
    tbl_ind = tbl_pr.find(qn("w:tblInd"))
    if tbl_ind is None:
        tbl_ind = OxmlElement("w:tblInd")
        tbl_pr.append(tbl_ind)
    tbl_ind.set(qn("w:w"), str(indent_dxa))
    tbl_ind.set(qn("w:type"), "dxa")
    layout = tbl_pr.find(qn("w:tblLayout"))
    if layout is None:
        layout = OxmlElement("w:tblLayout")
        tbl_pr.append(layout)
    layout.set(qn("w:type"), "fixed")

    grid = table._tbl.tblGrid
    for child in list(grid):
        grid.remove(child)
    for width in widths_dxa:
        col = OxmlElement("w:gridCol")
        col.set(qn("w:w"), str(width))
        grid.append(col)
    for row in table.rows:
        for cell, width in zip(row.cells, widths_dxa):
            tc_w = cell._tc.get_or_add_tcPr().find(qn("w:tcW"))
            if tc_w is None:
                tc_w = OxmlElement("w:tcW")
                cell._tc.get_or_add_tcPr().append(tc_w)
            tc_w.set(qn("w:w"), str(width))
            tc_w.set(qn("w:type"), "dxa")
            cell.width = Inches(width / 1440)
            margins = TOKENS["tables"]["cell_margins_dxa"]
            set_cell_margins(cell, **margins)


def add_field(run, instruction: str, display: str = "1") -> None:
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    text = OxmlElement("w:instrText")
    text.set(qn("xml:space"), "preserve")
    text.text = instruction
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    value = OxmlElement("w:t")
    value.text = display
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    for node in (begin, text, separate, value, end):
        run._r.append(node)


def set_picture_alt(shape, title: str, description: str) -> None:
    shape._inline.docPr.set("name", title)
    shape._inline.docPr.set("descr", description)


def configure_document(doc: Document) -> None:
    section = doc.sections[0]
    page = TOKENS["page"]
    section.page_width = Inches(page["width_in"])
    section.page_height = Inches(page["height_in"])
    section.top_margin = Inches(page["margins_in"]["top"])
    section.right_margin = Inches(page["margins_in"]["right"])
    section.bottom_margin = Inches(page["margins_in"]["bottom"])
    section.left_margin = Inches(page["margins_in"]["left"])
    section.header_distance = Inches(page["header_in"])
    section.footer_distance = Inches(page["footer_in"])

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = TOKENS["typography"]["body"]
    normal._element.rPr.rFonts.set(qn("w:ascii"), TOKENS["typography"]["body"])
    normal._element.rPr.rFonts.set(qn("w:hAnsi"), TOKENS["typography"]["body"])
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), TOKENS["typography"]["body"])
    normal.font.size = Pt(TOKENS["typography"]["body_pt"])
    normal.font.color.rgb = rgb(COLORS["anchor"])
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.space_after = Pt(TOKENS["typography"]["body_after_pt"])
    normal.paragraph_format.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    normal.paragraph_format.line_spacing = TOKENS["typography"]["body_line"]

    for style_name, key in (("Title", "h1"), ("Heading 1", "h1"),
                            ("Heading 2", "h2"), ("Heading 3", "h3")):
        st = styles[style_name]
        token = TOKENS["typography"][key]
        heading_font = BOLD_FAMILIES[TOKENS["typography"]["display"]]
        st.font.name = heading_font
        st._element.rPr.rFonts.set(qn("w:ascii"), heading_font)
        st._element.rPr.rFonts.set(qn("w:hAnsi"), heading_font)
        st._element.rPr.rFonts.set(qn("w:eastAsia"), heading_font)
        st.font.size = Pt(token["pt"])
        st.font.bold = False
        st.font.color.rgb = rgb(COLORS["anchor"])
        st.paragraph_format.space_before = Pt(token["before"])
        st.paragraph_format.space_after = Pt(token["after"])
        st.paragraph_format.line_spacing = 1.0
        st.paragraph_format.keep_with_next = True

    for style_name, size, color, font, bold in (
        ("Steersman Kicker", 7.7, COLORS["horizon"], TOKENS["typography"]["body"], True),
        ("Steersman Lead", 11.2, COLORS["anchor"], TOKENS["typography"]["body"], False),
        ("Steersman Label", 7.3, COLORS["muted"], TOKENS["typography"]["body"], True),
    ):
        if style_name not in styles:
            st = styles.add_style(style_name, WD_STYLE_TYPE.PARAGRAPH)
        else:
            st = styles[style_name]
        style_font, style_bold = resolved_font(font, bold)
        st.font.name = style_font
        st._element.rPr.rFonts.set(qn("w:ascii"), style_font)
        st._element.rPr.rFonts.set(qn("w:hAnsi"), style_font)
        st._element.rPr.rFonts.set(qn("w:eastAsia"), style_font)
        st.font.size = Pt(size)
        st.font.bold = style_bold
        st.font.color.rgb = rgb(color)

    settings = doc.settings._element
    update = settings.find(qn("w:updateFields"))
    if update is None:
        update = OxmlElement("w:updateFields")
        settings.append(update)
    update.set(qn("w:val"), "true")

    header = section.header
    p = header.paragraphs[0]
    p.clear()
    set_para(p, align=WD_ALIGN_PARAGRAPH.LEFT)
    p.paragraph_format.tab_stops.add_tab_stop(Inches(7.13), WD_TAB_ALIGNMENT.RIGHT)
    set_run(p.add_run("STEERSMAN  /  PRODUCT BROCHURE"), size=7.2, color=COLORS["anchor"], bold=True)
    set_run(p.add_run("\tSTEER YOUR OWN WAY"), size=7.2, color=COLORS["horizon"], bold=True)

    footer = section.footer
    p = footer.paragraphs[0]
    p.clear()
    set_para(p, align=WD_ALIGN_PARAGRAPH.LEFT)
    p.paragraph_format.tab_stops.add_tab_stop(Inches(7.13), WD_TAB_ALIGNMENT.RIGHT)
    set_run(p.add_run("steersmanbrewery.com  /  @steersmanbrewery"), size=6.8, color=COLORS["muted"])
    set_run(p.add_run("\t"), size=6.8, color=COLORS["muted"])
    run = p.add_run()
    set_run(run, size=6.8, color=COLORS["muted"], bold=True)
    add_field(run, " PAGE ", "1")
    set_run(p.add_run(" / 10"), size=6.8, color=COLORS["muted"], bold=True)


def crop_assets(products: list[dict]) -> dict[str, Path]:
    crops = GENERATED / "product-crops"
    crops.mkdir(parents=True, exist_ok=True)
    result: dict[str, Path] = {}
    for product in products:
        source = MASTERS / PRODUCT_ASSETS[product["slug"]]
        image = Image.open(source).convert("RGBA")
        bbox = image.getchannel("A").getbbox()
        if bbox is None:
            raise ValueError(f"No visible pixels in {source}")
        pad = 24
        left = max(0, bbox[0] - pad)
        top = max(0, bbox[1] - pad)
        right = min(image.width, bbox[2] + pad)
        bottom = min(image.height, bbox[3] + pad)
        out = crops / (Path(PRODUCT_ASSETS[product["slug"]]).stem + ".jpg")
        cropped = image.crop((left, top, right, bottom))
        cropped.thumbnail((1400, 1400), Image.Resampling.LANCZOS)
        flattened = Image.new("RGB", cropped.size, "white")
        flattened.paste(cropped, mask=cropped.getchannel("A"))
        flattened.save(out, quality=94, optimize=True, progressive=True)
        result[product["slug"]] = out
    return result


def make_lineup(crops: dict[str, Path], products: list[dict]) -> Path:
    target_h = 980
    gap = 45
    resized = []
    for product in products:
        im = Image.open(crops[product["slug"]]).convert("RGBA")
        height = target_h if product["category"] == "craft-beer" else 700
        width = round(im.width * height / im.height)
        resized.append(im.resize((width, height), Image.Resampling.LANCZOS))
    width = sum(im.width for im in resized) + gap * (len(resized) - 1)
    canvas = Image.new("RGBA", (width, target_h), (255, 255, 255, 255))
    x = 0
    for im in resized:
        canvas.alpha_composite(im, (x, target_h - im.height))
        x += im.width + gap
    out = GENERATED / "steersman-lineup.jpg"
    out.parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(out, quality=92, optimize=True, progressive=True)
    return out


def add_kicker(container, text: str, *, color: str = COLORS["horizon"], after: float = 4):
    p = container.add_paragraph(style="Steersman Kicker")
    set_para(p, after=after, line=1.0, keep_next=True)
    set_run(p.add_run(text.upper()), size=7.7, color=color, bold=True)
    return p


def add_title(container, text: str, *, size: float = 31, color: str = COLORS["anchor"],
              after: float = 5, align=WD_ALIGN_PARAGRAPH.LEFT):
    p = container.add_paragraph(style="Heading 1")
    set_para(p, after=after, line=0.95, align=align, keep_next=True)
    set_run(p.add_run(text), font=TOKENS["typography"]["display"], size=size,
            color=color, bold=True)
    return p


def add_language_header(cell, label: str, accent: str) -> None:
    p = cell.paragraphs[0]
    p.clear()
    set_para(p, after=7, line=1.0, keep_next=True)
    set_run(p.add_run(label), size=7.3, color=accent, bold=True)


def add_story_page(doc: Document, data: dict, lineup: Path) -> None:
    p = doc.add_paragraph()
    set_para(p, before=7, after=5, align=WD_ALIGN_PARAGRAPH.CENTER)
    r = p.add_run()
    shape = r.add_picture(str(LOGO), width=Inches(0.66))
    set_picture_alt(shape, "STEERSMAN logomark", "Official new STEERSMAN anchor logomark")

    add_title(doc, "STEERSMAN", size=48, after=2, align=WD_ALIGN_PARAGRAPH.CENTER)
    add_text(doc, data["meta"]["tagline"], font=TOKENS["typography"]["display"],
             size=15.5, color=COLORS["horizon"], bold=True, after=13,
             align=WD_ALIGN_PARAGRAPH.CENTER)
    add_kicker(doc, f"{data['story']['eyebrow']['en']}  /  {data['story']['eyebrow']['vi']}",
               color=COLORS["horizon"], after=4)
    add_title(doc, data["story"]["title"]["en"], size=19, after=2)
    add_text(doc, data["story"]["title"]["vi"], font=TOKENS["typography"]["display"],
             size=12.2, color=COLORS["horizon"], bold=True, after=7)

    table = doc.add_table(rows=1, cols=2)
    set_table_geometry(table, [5130, 5130])
    set_table_borders(table, inside_v=True)
    en, vi = table.rows[0].cells
    for cell in (en, vi):
        clear_cell(cell)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.TOP
    add_language_header(en, "ENGLISH", COLORS["horizon"])
    add_language_header(vi, "TIẾNG VIỆT", COLORS["horizon"])
    for block in data["story"]["body"]:
        add_text(en, block["en"], size=8.6, after=4.2, line=1.14)
        add_text(vi, block["vi"], size=8.6, after=4.2, line=1.14)
    add_text(en, data["story"]["closing"]["en"], size=8.9, color=COLORS["horizon"],
             bold=True, after=0)
    add_text(vi, data["story"]["closing"]["vi"], size=8.9, color=COLORS["horizon"],
             bold=True, after=0)

    p = doc.add_paragraph()
    set_para(p, before=5, after=0, align=WD_ALIGN_PARAGRAPH.CENTER)
    shape = p.add_run().add_picture(str(lineup), width=Inches(6.25))
    set_picture_alt(shape, "STEERSMAN lineup", "Four craft beer bottles and four hard soda cans")


def add_product_page(doc: Document, product: dict, image_path: Path, page_number: int,
                     hard_soda_claims: list[dict]) -> None:
    accent = PRODUCT_COLORS[product["slug"]]
    category = "CRAFT BEER / BIA THỦ CÔNG" if product["category"] == "craft-beer" else "HARD SODA / SODA CÓ CỒN"
    add_kicker(doc, f"{page_number:02d}  /  10   ·   {category}", color=accent, after=3)
    add_title(doc, product["name"], size=31, color=COLORS["anchor"], after=0)
    add_text(doc, f"{product['style']['en']}  /  {product['style']['vi']}",
             font=TOKENS["typography"]["display"], size=10.7, color=accent,
             bold=True, after=3)

    p = doc.add_paragraph()
    set_para(p, after=3, align=WD_ALIGN_PARAGRAPH.CENTER)
    image_width = 0.78 if product["category"] == "craft-beer" else 1.42
    shape = p.add_run().add_picture(str(image_path), width=Inches(image_width))
    set_picture_alt(shape, f"{product['name']} product", f"{product['name']} {product['style']['en']} packaging")

    specs = [("ABV / ĐỘ CỒN", f"{product['abv']}%")]
    if product["category"] == "craft-beer":
        specs.append(("IBU", str(product["ibu"])))
    specs.append(("VOLUME / DUNG TÍCH", f"{product['volumeMl']} ml"))
    if product["category"] == "hard-soda":
        specs.append(("CLAIMS", "REAL FRUIT · GLUTEN FREE"))
    spec_table = doc.add_table(rows=1, cols=len(specs))
    widths = [TOKENS["page"]["table_width_dxa"] // len(specs)] * len(specs)
    widths[-1] += TOKENS["page"]["table_width_dxa"] - sum(widths)
    set_table_geometry(spec_table, widths)
    set_table_borders(spec_table, outer=True, inside_v=True)
    for cell, (label, value) in zip(spec_table.rows[0].cells, specs):
        clear_cell(cell)
        set_cell_shading(cell, "F4F1E5")
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        set_para(p, after=1, align=WD_ALIGN_PARAGRAPH.CENTER)
        set_run(p.add_run(label), size=6.5, color=COLORS["muted"], bold=True)
        p = cell.add_paragraph()
        set_para(p, align=WD_ALIGN_PARAGRAPH.CENTER)
        set_run(p.add_run(value), font=TOKENS["typography"]["display"],
                size=11.2 if label == "CLAIMS" else 15, color=accent, bold=True)

    unit_price = product["unitPrice"]
    is_beer = product["category"] == "craft-beer"
    unit_en = "bottle" if is_beer else "can"
    unit_vi = "chai" if is_beer else "lon"
    price_labels = (
        (f"Price / {unit_en}", f"Giá {unit_vi}", product["bottleCanPrice"], product["bottleCanPrice"]),
        ("Box of 24", "Thùng 24", product["boxOf24Price"], product["boxOf24Price"]),
        (f"Unit price / {unit_en}", f"Đơn giá / {unit_vi}", unit_price["en"], unit_price["vi"]),
        ("Keg — 20 liters", "Keg — 20 lít", product["kegPrice"], product["kegPrice"]),
        (f"Recommended selling price / {unit_en}", f"Giá bán lẻ đề xuất / {unit_vi}",
         product["recommendedBottleCanPrice"], product["recommendedBottleCanPrice"]),
    )
    price_table = doc.add_table(rows=3, cols=2)
    widths = [TOKENS["page"]["table_width_dxa"] // 2] * 2
    set_table_geometry(price_table, widths)
    set_table_borders(price_table, outer=True, inside_h=True, inside_v=True)
    final_price_cell = price_table.cell(2, 0).merge(price_table.cell(2, 1))
    price_cells = [cell for row in price_table.rows[:2] for cell in row.cells] + [final_price_cell]
    for cell, (en_label, vi_label, en_value, vi_value) in zip(price_cells, price_labels):
        clear_cell(cell)
        set_cell_shading(cell, "FBFAF5")
        set_cell_margins(cell, top=48, start=100, bottom=48, end=100)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        set_para(p, after=1, line=1.0, align=WD_ALIGN_PARAGRAPH.CENTER)
        set_run(p.add_run(en_label.upper()), size=5.7, color=COLORS["muted"], bold=True)
        p = cell.add_paragraph()
        set_para(p, after=1.5, line=1.0, align=WD_ALIGN_PARAGRAPH.CENTER)
        set_run(p.add_run(vi_label.upper()), size=5.7, color=COLORS["muted"], bold=True)
        p = cell.add_paragraph()
        set_para(p, line=1.0, align=WD_ALIGN_PARAGRAPH.CENTER)
        set_run(p.add_run(en_value), font=TOKENS["typography"]["display"],
                size=11.8, color=accent, bold=True)
        if vi_value != en_value:
            p = cell.add_paragraph()
            set_para(p, line=1.0, align=WD_ALIGN_PARAGRAPH.CENTER)
            set_run(p.add_run(vi_value), size=8.2, color=COLORS["muted"], bold=True)

    labels = {
        "en": {"description": "Description", "aroma": "Aroma", "flavor": "Flavor", "mouthfeel": "Mouthfeel", "ingredients": "Ingredients"},
        "vi": {"description": "Mô tả", "aroma": "Hương thơm", "flavor": "Nốt vị", "mouthfeel": "Cảm giác", "ingredients": "Thành phần"},
    }
    keys = ["description", "aroma", "flavor", "mouthfeel"]
    if "ingredients" in product:
        keys.append("ingredients")
    detail_table = doc.add_table(rows=len(keys) + 1, cols=2)
    set_table_geometry(detail_table, [5130, 5130])
    set_table_borders(detail_table, outer=True, inside_h=True, inside_v=True)
    for cell, label in zip(detail_table.rows[0].cells, ("ENGLISH", "TIẾNG VIỆT")):
        clear_cell(cell)
        set_cell_shading(cell, COLORS["anchor"])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        set_para(p, align=WD_ALIGN_PARAGRAPH.CENTER)
        set_run(p.add_run(label), size=7.2, color="FFFFFF", bold=True)

    for row, key in zip(detail_table.rows[1:], keys):
        for cell, lang in zip(row.cells, ("en", "vi")):
            clear_cell(cell)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            source = product[key] if key in ("description", "ingredients") else product["sensory"][key]
            p = cell.paragraphs[0]
            set_para(p, after=1.5, keep_next=True)
            set_run(p.add_run(labels[lang][key].upper()), size=6.7, color=accent, bold=True)
            p = cell.add_paragraph()
            set_para(p, line=1.10)
            body_size = 8.0 if key == "ingredients" else (8.8 if key == "description" else 8.2)
            set_run(p.add_run(source[lang]), size=body_size, color=COLORS["anchor"],
                    bold=key == "description")

def add_pack_cell(cell, option: dict, accent: str) -> None:
    clear_cell(cell)
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    add_text(cell, option["title"]["en"], font=TOKENS["typography"]["display"],
             size=12, color=accent, bold=True, after=1.5)
    add_text(cell, option["title"]["vi"], font=TOKENS["typography"]["display"],
             size=9.2, color=COLORS["anchor"], bold=True, after=4)
    add_text(cell, option["description"]["en"], size=8.2, after=2.2, line=1.12)
    add_text(cell, option["description"]["vi"], size=8.2, color=COLORS["muted"],
             after=0, line=1.12)


def add_pack_page(doc: Document, data: dict, lineup: Path) -> None:
    packs = data["packs"]
    add_kicker(doc, "10  /  10   ·   PACKS / QUY CÁCH", color=COLORS["beacon"], after=3)
    add_title(doc, packs["title"]["en"], size=27, after=0)
    add_text(doc, packs["title"]["vi"], font=TOKENS["typography"]["display"],
             size=13, color=COLORS["horizon"], bold=True, after=5)

    intro = doc.add_table(rows=1, cols=2)
    set_table_geometry(intro, [5130, 5130])
    set_table_borders(intro, inside_v=True)
    for cell, lang in zip(intro.rows[0].cells, ("en", "vi")):
        clear_cell(cell)
        add_language_header(cell, "ENGLISH" if lang == "en" else "TIẾNG VIỆT", COLORS["horizon"])
        add_text(cell, packs["intro"][lang], size=9.3, after=0, line=1.14)

    p = doc.add_paragraph()
    set_para(p, before=5, after=4, align=WD_ALIGN_PARAGRAPH.CENTER)
    shape = p.add_run().add_picture(str(lineup), width=Inches(5.7))
    set_picture_alt(shape, "STEERSMAN lineup", "Four craft beer bottles and four hard soda cans")

    options = {o["id"]: o for o in packs["options"]}
    table = doc.add_table(rows=3, cols=3)
    set_table_geometry(table, [2100, 4080, 4080])
    set_table_borders(table, outer=True, inside_h=True, inside_v=True)
    headers = ("LINE / DÒNG", "MIXED 4 / LỐC 4", "CASE 24 / THÙNG 24")
    for cell, label in zip(table.rows[0].cells, headers):
        clear_cell(cell)
        set_cell_shading(cell, COLORS["anchor"])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        set_para(p, align=WD_ALIGN_PARAGRAPH.CENTER)
        set_run(p.add_run(label), size=7.0, color="FFFFFF", bold=True)

    rows = (
        ("CRAFT BEER\nBIA THỦ CÔNG", "craft-beer-mixed-4", "craft-beer-case-24", COLORS["horizon"]),
        ("HARD SODA\nSODA CÓ CỒN", "hard-soda-mixed-4", "hard-soda-case-24", "E44970"),
    )
    for row, (line, four, twenty_four, accent) in zip(table.rows[1:], rows):
        clear_cell(row.cells[0])
        set_cell_shading(row.cells[0], "F4F1E5")
        row.cells[0].vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = row.cells[0].paragraphs[0]
        set_para(p, align=WD_ALIGN_PARAGRAPH.CENTER)
        first, second = line.split("\n")
        set_run(p.add_run(first + "\n"), font=TOKENS["typography"]["display"], size=10.4, color=accent, bold=True)
        set_run(p.add_run(second), size=7.1, color=COLORS["muted"], bold=True)
        add_pack_cell(row.cells[1], options[four], accent)
        add_pack_cell(row.cells[2], options[twenty_four], accent)

    footer = data["footer"]
    p = doc.add_paragraph()
    set_para(p, before=7, after=1, align=WD_ALIGN_PARAGRAPH.CENTER)
    set_run(p.add_run(footer["contactLabel"]["en"].upper() + "  /  " + footer["contactLabel"]["vi"].upper()),
            size=7.2, color=COLORS["horizon"], bold=True)
    add_text(doc, f"{footer['website']}   ·   {footer['instagram']}",
             font=TOKENS["typography"]["display"], size=13.5, color=COLORS["anchor"],
             bold=True, after=3, align=WD_ALIGN_PARAGRAPH.CENTER)
    add_text(doc, footer["responsibleDrinking"]["en"] + "  /  " + footer["responsibleDrinking"]["vi"],
             size=7.3, color=COLORS["muted"], after=0, align=WD_ALIGN_PARAGRAPH.CENTER)


def page_break(doc: Document) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(0)
    p.add_run().add_break(WD_BREAK.PAGE)


def ttf_fs_type(data: bytes) -> int:
    if len(data) < 12:
        raise ValueError("Invalid TTF: missing offset table")
    num_tables = struct.unpack_from(">H", data, 4)[0]
    for index in range(num_tables):
        record = 12 + index * 16
        tag, _checksum, offset, length = struct.unpack_from(">4sIII", data, record)
        if tag == b"OS/2":
            if length < 10 or offset + 10 > len(data):
                raise ValueError("Invalid TTF: truncated OS/2 table")
            return struct.unpack_from(">H", data, offset + 8)[0]
    raise ValueError("Invalid TTF: OS/2 table not found")


def font_key(spec: dict, data: bytes) -> uuid.UUID:
    digest = hashlib.sha256(data).hexdigest()
    identity = f"https://steersmanbrewery.com/ooxml-font/{spec['part']}#{digest}"
    return uuid.uuid5(uuid.NAMESPACE_URL, identity)


def obfuscate_font(data: bytes, key: uuid.UUID) -> bytes:
    if len(data) < 32:
        raise ValueError("Invalid TTF: fewer than 32 bytes")
    # ECMA-388 D.2: reverse the GUID's little-endian byte layout and repeat once.
    mask = key.bytes_le[::-1]
    result = bytearray(data)
    for index in range(32):
        result[index] ^= mask[index % 16]
    return bytes(result)


def xml_bytes(root: ET.Element, namespaces: tuple[tuple[str, str], ...]) -> bytes:
    for prefix, namespace in namespaces:
        ET.register_namespace(prefix, namespace)
    return ET.tostring(root, encoding="UTF-8", xml_declaration=True)


def embed_fonts(docx_path: Path) -> None:
    with zipfile.ZipFile(docx_path) as source_zip:
        entries = [(info, source_zip.read(info.filename)) for info in source_zip.infolist()]
    by_name = {info.filename: data for info, data in entries}

    font_table = ET.fromstring(by_name["word/fontTable.xml"])
    rels_name = "word/_rels/fontTable.xml.rels"
    if rels_name in by_name:
        rels = ET.fromstring(by_name[rels_name])
    else:
        rels = ET.Element(f"{{{REL_NS}}}Relationships")
    content_types = ET.fromstring(by_name["[Content_Types].xml"])

    embedded_parts: dict[str, bytes] = {}
    for index, spec in enumerate(FONT_EMBEDS, start=1):
        raw = spec["source"].read_bytes()
        fs_type = ttf_fs_type(raw)
        if fs_type & 0x0002 or fs_type & 0x0200:
            raise PermissionError(f"Font embedding prohibited by fsType={fs_type:#06x}: {spec['source']}")

        key = font_key(spec, raw)
        rid = f"rIdSteersmanFont{index}"
        target = spec["part"].removeprefix("word/")

        for rel in list(rels):
            if rel.get("Id") == rid or rel.get("Target") == target:
                rels.remove(rel)
        ET.SubElement(rels, f"{{{REL_NS}}}Relationship", {
            "Id": rid,
            "Type": FONT_REL_TYPE,
            "Target": target,
        })

        font = next((node for node in font_table.findall(f"{{{W_NS}}}font")
                     if node.get(f"{{{W_NS}}}name") == spec["family"]), None)
        if font is None:
            font = ET.SubElement(font_table, f"{{{W_NS}}}font", {f"{{{W_NS}}}name": spec["family"]})
            ET.SubElement(font, f"{{{W_NS}}}family", {f"{{{W_NS}}}val": "swiss"})
            ET.SubElement(font, f"{{{W_NS}}}pitch", {f"{{{W_NS}}}val": "variable"})
        for node in list(font):
            if node.tag in {f"{{{W_NS}}}embedRegular", f"{{{W_NS}}}embedBold",
                            f"{{{W_NS}}}embedItalic", f"{{{W_NS}}}embedBoldItalic"}:
                font.remove(node)
        ET.SubElement(font, f"{{{W_NS}}}embedRegular", {
            f"{{{R_NS}}}id": rid,
            f"{{{W_NS}}}fontKey": "{" + str(key).upper() + "}",
        })
        embedded_parts[spec["part"]] = obfuscate_font(raw, key)

    for node in list(content_types):
        if node.tag == f"{{{CT_NS}}}Default" and node.get("Extension", "").lower() == "odttf":
            content_types.remove(node)
    ET.SubElement(content_types, f"{{{CT_NS}}}Default", {
        "Extension": "odttf",
        "ContentType": FONT_CONTENT_TYPE,
    })

    replacements = {
        "word/fontTable.xml": xml_bytes(font_table, (
            ("w", W_NS), ("r", R_NS),
            ("mc", "http://schemas.openxmlformats.org/markup-compatibility/2006"),
            ("w14", "http://schemas.microsoft.com/office/word/2010/wordml"),
        )),
        rels_name: xml_bytes(rels, (("", REL_NS),)),
        "[Content_Types].xml": xml_bytes(content_types, (("", CT_NS),)),
    }

    with tempfile.NamedTemporaryFile(dir=docx_path.parent, suffix=".docx", delete=False) as handle:
        temp_path = Path(handle.name)
    try:
        with zipfile.ZipFile(temp_path, "w") as output_zip:
            original_names = set()
            for info, data in entries:
                original_names.add(info.filename)
                output_zip.writestr(info, replacements.get(info.filename, data))
            for name, data in replacements.items():
                if name not in original_names:
                    info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
                    info.compress_type = zipfile.ZIP_DEFLATED
                    output_zip.writestr(info, data)
            for name, data in embedded_parts.items():
                info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                output_zip.writestr(info, data)
        temp_path.replace(docx_path)
    finally:
        if temp_path.exists():
            temp_path.unlink()


def audit(docx_path: Path, products: list[dict]) -> None:
    with zipfile.ZipFile(docx_path) as zf:
        names = set(zf.namelist())
        xml = zf.read("word/document.xml").decode("utf-8")
        breaks = len(re.findall(r'<w:br[^>]+w:type="page"', xml))
        plain = re.sub(r"<[^>]+>", " ", xml)
        if breaks != 9:
            raise AssertionError(f"Expected 9 explicit page breaks, found {breaks}")
        for product in products:
            if product["name"] not in plain:
                raise AssertionError(f"Missing product name: {product['name']}")
            for key in ("bottleCanPrice", "kegPrice", "boxOf24Price", "recommendedBottleCanPrice"):
                if product[key] not in plain:
                    raise AssertionError(f"Missing {key} for {product['name']}: {product[key]}")
            for value in product["unitPrice"].values():
                if value not in plain:
                    raise AssertionError(f"Missing unitPrice for {product['name']}: {value}")
        for label in ("PRICE / BOTTLE", "PRICE / CAN", "KEG — 20 LITERS", "BOX OF 24",
                      "UNIT PRICE / BOTTLE", "UNIT PRICE / CAN",
                      "RECOMMENDED SELLING PRICE / BOTTLE", "RECOMMENDED SELLING PRICE / CAN"):
            if label not in plain.upper():
                raise AssertionError(f"Missing price label: {label}")



def main() -> None:
    data = json.loads(CONTENT.read_text(encoding="utf-8"))
    products = data["products"]
    if len(products) != 8:
        raise AssertionError("The brochure requires exactly eight products")
    crops = crop_assets(products)
    lineup = make_lineup(crops, products)

    doc = Document()
    configure_document(doc)
    doc.core_properties.title = "STEERSMAN Brochure - English / Tiếng Việt"
    doc.core_properties.subject = "STEERSMAN bilingual product brochure"
    doc.core_properties.author = "STEERSMAN"
    doc.core_properties.keywords = "STEERSMAN, craft beer, hard soda, bilingual"

    add_story_page(doc, data, lineup)
    page_break(doc)
    hard_soda_claims = data["categories"]["hard-soda"]["claims"]
    for index, product in enumerate(products, start=2):
        add_product_page(doc, product, crops[product["slug"]], index, hard_soda_claims)
        page_break(doc)
    add_pack_page(doc, data, lineup)

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUTPUT)
    audit(OUTPUT, products)
    print(OUTPUT)


if __name__ == "__main__":
    main()
