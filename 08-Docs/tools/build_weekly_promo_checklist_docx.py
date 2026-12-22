from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "Photoshoot Checklist" / "Steerman_Photoshoot_Checklist_Weekly_Promotion_2026-06-11.docx"
LOGO = ROOT / "assets" / "logo-steersman.png"

BRAND_DARK = "0A0805"
BRAND_SURFACE = "141008"
BRAND_AMBER = "C47C2B"
BRAND_CREAM = "F5E6C8"
BRAND_MUTED = "7A6547"
GRID = "D8D2C5"
LIGHT_FILL = "F7F1E8"
SOFT_FILL = "FBF7EF"
TEXT = "1F1F1F"

TABLE_WIDTH_DXA = 9360
TABLE_INDENT_DXA = 120


def rgb(hex_color):
    return RGBColor.from_string(hex_color)


def set_run(run, size=None, bold=None, italic=None, color=None, font="Calibri"):
    run.font.name = font
    run._element.rPr.rFonts.set(qn("w:ascii"), font)
    run._element.rPr.rFonts.set(qn("w:hAnsi"), font)
    run._element.rPr.rFonts.set(qn("w:cs"), font)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    if color is not None:
        run.font.color.rgb = rgb(color)


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_border(cell, color=GRID, size="4"):
    tc_pr = cell._tc.get_or_add_tcPr()
    borders = tc_pr.first_child_found_in("w:tcBorders")
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tc_pr.append(borders)
    for edge in ("top", "left", "bottom", "right"):
        tag = "w:{}".format(edge)
        element = borders.find(qn(tag))
        if element is None:
            element = OxmlElement(tag)
            borders.append(element)
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), size)
        element.set(qn("w:space"), "0")
        element.set(qn("w:color"), color)


def set_cell_margins(cell, top=80, start=120, bottom=80, end=120):
    tc_pr = cell._tc.get_or_add_tcPr()
    margins = tc_pr.first_child_found_in("w:tcMar")
    if margins is None:
        margins = OxmlElement("w:tcMar")
        tc_pr.append(margins)
    for key, value in {"top": top, "start": start, "bottom": bottom, "end": end}.items():
        node = margins.find(qn(f"w:{key}"))
        if node is None:
            node = OxmlElement(f"w:{key}")
            margins.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_cell_width(cell, width_dxa):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_w = tc_pr.find(qn("w:tcW"))
    if tc_w is None:
        tc_w = OxmlElement("w:tcW")
        tc_pr.append(tc_w)
    tc_w.set(qn("w:w"), str(width_dxa))
    tc_w.set(qn("w:type"), "dxa")


def set_table_geometry(table, widths_dxa):
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    table.autofit = False
    tbl_pr = table._tbl.tblPr
    tbl_w = tbl_pr.find(qn("w:tblW"))
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        tbl_pr.append(tbl_w)
    tbl_w.set(qn("w:w"), str(sum(widths_dxa)))
    tbl_w.set(qn("w:type"), "dxa")

    tbl_ind = tbl_pr.find(qn("w:tblInd"))
    if tbl_ind is None:
        tbl_ind = OxmlElement("w:tblInd")
        tbl_pr.append(tbl_ind)
    tbl_ind.set(qn("w:w"), str(TABLE_INDENT_DXA))
    tbl_ind.set(qn("w:type"), "dxa")

    layout = tbl_pr.find(qn("w:tblLayout"))
    if layout is None:
        layout = OxmlElement("w:tblLayout")
        tbl_pr.append(layout)
    layout.set(qn("w:type"), "fixed")

    existing_grid = table._tbl.tblGrid
    if existing_grid is not None:
        table._tbl.remove(existing_grid)
    grid = OxmlElement("w:tblGrid")
    for width in widths_dxa:
        col = OxmlElement("w:gridCol")
        col.set(qn("w:w"), str(width))
        grid.append(col)
    table._tbl.insert(1, grid)

    for row in table.rows:
        for idx, cell in enumerate(row.cells):
            set_cell_width(cell, widths_dxa[idx])
            set_cell_margins(cell)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER


def repeat_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)


def style_para(paragraph, before=0, after=6, line=1.25, align=None):
    paragraph.paragraph_format.space_before = Pt(before)
    paragraph.paragraph_format.space_after = Pt(after)
    paragraph.paragraph_format.line_spacing = line
    if align is not None:
        paragraph.alignment = align


def add_text(paragraph, text, size=11, bold=False, italic=False, color=TEXT, font="Calibri"):
    run = paragraph.add_run(text)
    set_run(run, size=size, bold=bold, italic=italic, color=color, font=font)
    return run


def clear_cell(cell):
    cell.text = ""
    return cell.paragraphs[0]


def add_heading(doc, text, level=1):
    p = doc.add_paragraph()
    if level == 1:
        style_para(p, before=18, after=10, line=1.15)
        add_text(p, text, size=16, bold=True, color=BRAND_DARK)
    elif level == 2:
        style_para(p, before=14, after=7, line=1.15)
        add_text(p, text, size=13, bold=True, color=BRAND_AMBER)
    else:
        style_para(p, before=10, after=5, line=1.15)
        add_text(p, text, size=12, bold=True, color=BRAND_DARK)
    return p


def add_body(doc, text, after=6):
    p = doc.add_paragraph()
    style_para(p, after=after)
    add_text(p, text, size=10.5, color=TEXT)
    return p


def add_note_box(doc, label, body):
    table = doc.add_table(rows=1, cols=1)
    set_table_geometry(table, [TABLE_WIDTH_DXA])
    cell = table.cell(0, 0)
    set_cell_shading(cell, LIGHT_FILL)
    set_cell_border(cell, color="E5D8C5", size="6")
    p = clear_cell(cell)
    style_para(p, after=2, line=1.2)
    add_text(p, label + ": ", size=10.5, bold=True, color=BRAND_DARK)
    add_text(p, body, size=10.5, color=TEXT)
    doc.add_paragraph().paragraph_format.space_after = Pt(3)


def add_simple_table(doc, headers, rows, widths_dxa, header_fill=BRAND_DARK):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    hdr = table.rows[0]
    repeat_header(hdr)
    for idx, header in enumerate(headers):
        cell = hdr.cells[idx]
        set_cell_shading(cell, header_fill)
        set_cell_border(cell, color=header_fill, size="6")
        p = clear_cell(cell)
        style_para(p, after=0, line=1.1, align=WD_ALIGN_PARAGRAPH.CENTER)
        add_text(p, header, size=8.5, bold=True, color=BRAND_CREAM)

    for row_idx, row_data in enumerate(rows):
        cells = table.add_row().cells
        for col_idx, value in enumerate(row_data):
            cell = cells[col_idx]
            set_cell_shading(cell, SOFT_FILL if row_idx % 2 == 0 else "FFFFFF")
            set_cell_border(cell, color=GRID, size="4")
            p = clear_cell(cell)
            align = WD_ALIGN_PARAGRAPH.CENTER if col_idx in (0, 1) else WD_ALIGN_PARAGRAPH.LEFT
            style_para(p, after=0, line=1.12, align=align)
            size = 8.4 if len(str(value)) > 85 else 8.8
            add_text(p, str(value), size=size, color=TEXT)
    set_table_geometry(table, widths_dxa)
    doc.add_paragraph().paragraph_format.space_after = Pt(4)
    return table


def add_checklist_table(doc, title, rows):
    add_heading(doc, title, level=2)
    headers = ["Done", "Ưu tiên", "Shot / cảnh cần chụp", "Setup, góc máy, chi tiết bắt buộc", "Output dùng cho design"]
    widths = [620, 760, 2260, 3680, 2040]
    return add_simple_table(doc, headers, rows, widths)


def configure_styles(doc):
    section = doc.sections[0]
    section.page_width = Inches(8.5)
    section.page_height = Inches(11)
    section.orientation = WD_ORIENT.PORTRAIT
    for s in doc.sections:
        s.top_margin = Inches(1)
        s.bottom_margin = Inches(1)
        s.left_margin = Inches(1)
        s.right_margin = Inches(1)
        s.header_distance = Inches(0.492)
        s.footer_distance = Inches(0.492)

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Calibri"
    normal._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
    normal._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
    normal.font.size = Pt(11)
    normal.font.color.rgb = rgb(TEXT)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.25

    for name, size, color, before, after in [
        ("Heading 1", 16, BRAND_DARK, 18, 10),
        ("Heading 2", 13, BRAND_AMBER, 14, 7),
        ("Heading 3", 12, BRAND_DARK, 10, 5),
    ]:
        style = styles[name]
        style.font.name = "Calibri"
        style._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
        style._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = rgb(color)
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)
        style.paragraph_format.line_spacing = 1.25

    header = section.header
    header_p = header.paragraphs[0]
    style_para(header_p, after=0, line=1.0)
    add_text(header_p, "Steerman weekly promotion photoshoot checklist", size=8.5, color=BRAND_MUTED)
    header_p.alignment = WD_ALIGN_PARAGRAPH.RIGHT

    footer = section.footer
    footer_p = footer.paragraphs[0]
    style_para(footer_p, after=0, line=1.0)
    add_text(footer_p, "Dùng để tick shot trong ngày chụp - ưu tiên ảnh có khoảng trống để designer đặt copy.", size=8, color=BRAND_MUTED)
    footer_p.alignment = WD_ALIGN_PARAGRAPH.CENTER


def add_cover(doc):
    if LOGO.exists():
        p_logo = doc.add_paragraph()
        style_para(p_logo, after=8, align=WD_ALIGN_PARAGRAPH.LEFT)
        run = p_logo.add_run()
        run.add_picture(str(LOGO), width=Inches(1.15))

    p = doc.add_paragraph()
    style_para(p, before=0, after=4, line=1.0)
    add_text(p, "Steerman Weekly Promotion", size=24, bold=True, color=BRAND_DARK)

    p2 = doc.add_paragraph()
    style_para(p2, after=10, line=1.15)
    add_text(p2, "Photoshoot checklist cho quán bia, beer product và đồ ăn", size=13.5, color=BRAND_AMBER, bold=True)

    meta_rows = [
        ("Ngày chụp", "11/06/2026"),
        ("Mục tiêu", "Tạo thư viện ảnh để thiết kế weekly promotion: feed, story, poster, website banner."),
        ("Mood hình", "Dim bar lighting, warm amber glow, industrial-meets-artisan; tránh nền quá sáng hoặc quá lộn xộn."),
        ("Nguyên tắc fit design", "Mỗi concept cần ít nhất 1 ảnh có khoảng trống 30-40% cho headline, giá và điều kiện promo."),
    ]
    table = doc.add_table(rows=0, cols=2)
    table.style = "Table Grid"
    for idx, (label, value) in enumerate(meta_rows):
        cells = table.add_row().cells
        for c in cells:
            set_cell_border(c, color="E5D8C5", size="4")
            set_cell_shading(c, LIGHT_FILL if idx % 2 == 0 else "FFFFFF")
        p_label = clear_cell(cells[0])
        style_para(p_label, after=0, line=1.15)
        add_text(p_label, label, size=9.5, bold=True, color=BRAND_DARK)
        p_value = clear_cell(cells[1])
        style_para(p_value, after=0, line=1.15)
        add_text(p_value, value, size=9.5, color=TEXT)
    set_table_geometry(table, [1700, 7660])

    add_note_box(
        doc,
        "Must-have",
        "Chụp RAW + JPG. Với mỗi cảnh quan trọng, lấy đủ 9:16 vertical, 4:5 feed, 1:1 crop-safe và 16:9 ngang. Không đặt chữ/giá vào ảnh gốc; để designer xử lý text sau.",
    )


def content():
    quick_rows = [
        ("[ ]", "A", "Beer flight hero", "Flight tray đủ ly, bọt đẹp, trên bàn tối/amber; chụp 45 độ và top-down.", "Monday Flight Club; 4:5 + 9:16"),
        ("[ ]", "A", "Beer + wings combo", "Ly bia đầu tiên cạnh 2-piece taster wings, sauce rõ, hơi nóng/độ giòn nhìn thấy.", "Tuesday promo; 4:5 + square"),
        ("[ ]", "A", "Ladies' Night cheers", "2-4 bạn nữ cụng ly craft beer/hard soda taster; vui nhưng sang, xin consent nếu có khách.", "Wednesday hero; 9:16 + 4:5"),
        ("[ ]", "A", "Shooter lineup", "3-6 shooter glasses trên bar, ánh amber, có khoảng trống nền tối phía trên.", "Sunday Shooters; story/poster"),
        ("[ ]", "A", "Bar interior wide", "Toàn cảnh quầy bar/tap wall, đèn ấm, ít rác visual; lấy cả có người và không người.", "Background flexible Thu/Fri/Sat"),
        ("[ ]", "A", "Product label clean set", "Từng lon/chai front label + 3/4 angle, condensation nhẹ, nền tối sạch.", "Cutout/product library"),
        ("[ ]", "A", "Pour shot", "Bartender rót bia, foam head đẹp, tap/logo phía sau nếu có.", "Reels/story/B-roll"),
        ("[ ]", "B", "Food spread", "2-3 món ăn + beer đặt như bàn khách order thật; chụp 45 độ và overhead.", "Generic food promo"),
        ("[ ]", "B", "Exterior/signage", "Mặt tiền/bảng hiệu lúc chiều tối hoặc đèn đã bật; có negative space.", "Cover/background"),
        ("[ ]", "B", "Table lifestyle", "Tay cầm ly, bạn bè cười, không che label; giữ nét tự nhiên.", "Social carousel"),
        ("[ ]", "C", "Menu/brand detail", "Menu, coaster, logo, tap handle, neon, texture gỗ/kim loại.", "Design texture overlays"),
        ("[ ]", "C", "Empty safe backgrounds", "Bàn tối, tường texture, bar blur bokeh, không có chủ thể chính.", "Text-heavy poster variants"),
    ]

    setup_rows = [
        ("[ ]", "A", "Safe zone cho text", "Mỗi cảnh hero chụp thêm 1 frame có khoảng trống 30-40% ở trái/phải hoặc phía trên.", "Headline + price + terms"),
        ("[ ]", "A", "Không crop sát sản phẩm", "Chừa viền quanh lon/chai/ly; không cắt mất label, foam, tay hoặc plate.", "Designer dễ resize"),
        ("[ ]", "A", "Chụp sạch rồi chụp lifestyle", "Lấy bản sản phẩm/food không tay người trước, sau đó mới thêm tay/cụng ly/action.", "Có cả clean asset và human asset"),
        ("[ ]", "A", "Giữ màu brand", "Ưu tiên nền tối, gỗ, kim loại, amber glow; tránh ánh trắng gắt làm bia bị nhạt.", "Đúng mood Steerman"),
        ("[ ]", "A", "Label readable", "Tất cả product hero cần ít nhất 1 ảnh label nhìn thẳng, nét, không phản chiếu mạnh.", "Product recognition"),
        ("[ ]", "B", "Depth variant", "Chụp một bản f/1.8-f/2.8 bokeh và một bản f/5.6 rõ nhiều vật thể.", "Hero và menu/social"),
        ("[ ]", "B", "Crop ratio đủ", "Mỗi set chính: 9:16, 4:5, 1:1, 16:9. Đừng chỉ crop từ 1 ảnh ngang.", "Story, feed, banner"),
        ("[ ]", "C", "Slate/file note", "Chụp nhanh 1 tấm ghi tên concept trước mỗi set nếu có nhiều món/beer.", "Dễ sort ảnh sau buổi chụp"),
    ]

    venue_rows = [
        ("[ ]", "A", "Wide bar / tap wall", "Góc rộng nhìn thấy quầy, vòi tap, ánh đèn; sạch bàn, không vật dụng thừa.", "Background chính weekly poster"),
        ("[ ]", "A", "Bar counter hero", "Mặt bàn bar làm foreground, nền tap wall blur; chừa 1 phía trống.", "Poster headline overlay"),
        ("[ ]", "A", "Exterior/signage at dusk", "Mặt tiền hoặc biển hiệu có đèn, trời chưa quá đen; lấy ngang và dọc.", "Cover, event announcement"),
        ("[ ]", "B", "Seating atmosphere", "Bàn ghế, booth, ánh đèn, không gian khách ngồi; tránh mặt khách quá rõ nếu chưa consent.", "Lifestyle background"),
        ("[ ]", "B", "Tap handles close-up", "Close-up vòi bia, tay bartender mở tap, beer stream rõ.", "B-roll, carousel detail"),
        ("[ ]", "B", "Logo detail", "Logo trên ly, coaster, tường, menu hoặc bảng hiệu; nền gọn.", "Brand recognition"),
        ("[ ]", "B", "Texture plates", "Gỗ, kim loại, tường, menu, ánh amber/bokeh; không chủ thể chính.", "Background cho copy dài"),
        ("[ ]", "C", "Staff action", "Bartender setup ly, lau quầy, phục vụ order; tự nhiên, không nhìn máy quá nhiều.", "Reels/social story"),
        ("[ ]", "C", "Table ready-to-serve", "Bàn đã setup ly, coaster, khăn giấy, menu; không món ăn.", "Transition slide"),
        ("[ ]", "C", "Ambient vertical pan", "Dọc 9:16 từ logo/quầy xuống beer/food; chụp thêm vài still frames.", "Story template"),
    ]

    product_rows = [
        ("[ ]", "A", "Flight tray front hero", "Khay tasting đủ ly, từ thấp đến cao; ánh vào màu bia, foam đều.", "Monday Flight Club"),
        ("[ ]", "A", "Flight tray top-down", "Top-down 90 độ, ly thẳng hàng, mặt bàn sạch; chừa vùng trống trên/dưới.", "Price/comparison layout"),
        ("[ ]", "A", "Individual can/bottle front", "Từng SKU đặt thẳng, label đọc được, không méo; chụp cả lon/chai khô và có condensation.", "Product cutout/library"),
        ("[ ]", "A", "Individual 3/4 angle", "Mỗi SKU xoay 30-45 độ, thêm ly bia đúng màu nếu có.", "Poster product hero"),
        ("[ ]", "A", "Beer pour into glass", "Bắt khoảnh khắc dòng bia + foam; nền tối, tay gọn, logo ly nếu có.", "Motion/action asset"),
        ("[ ]", "B", "Lineup all beers", "Toàn bộ lon/chai/ly xếp tier hoặc hàng ngang; label không chồng lên nhau.", "Brand range shot"),
        ("[ ]", "B", "Glass beauty shot", "Ly bia đầy với foam 1-2 cm, đèn xuyên sau ly, giọt nước đẹp.", "Generic craft beer promo"),
        ("[ ]", "B", "Hard soda tasters", "Các taster hard soda nhiều màu, có ly nhỏ hoặc lon tương ứng.", "Wednesday Ladies' Night"),
        ("[ ]", "B", "Beer color comparison", "4-6 ly tasting theo dải màu, chụp ngang và top-down.", "Flight education/social"),
        ("[ ]", "B", "Hand holding taster", "Một tay cầm ly taster, background bar blur; tránh móng/tay che ly.", "Human-scale product"),
        ("[ ]", "C", "Macro foam/bubbles", "Cận bọt, condensation, ánh amber; không cần label.", "Texture/detail slide"),
        ("[ ]", "C", "Product on coaster", "Lon/chai/ly đặt trên coaster/logo; sạch viền, có bóng đổ.", "Template thumbnail"),
        ("[ ]", "C", "Bottle cap/can tab detail", "Cận nắp, tab, label texture, giọt nước.", "Design accents"),
    ]

    food_rows = [
        ("[ ]", "A", "2-piece taster wings + beer", "Đúng 2 miếng wings cạnh ly bia đầu tiên; sauce rõ, plate sạch, beer không che món.", "Tuesday promo hero"),
        ("[ ]", "A", "Wings macro", "Cận texture giòn, sốt bóng, hơi nóng nếu có; tránh plate quá trống.", "Food craving shot"),
        ("[ ]", "A", "Food + beer pairing", "Một món ăn chính đặt cạnh craft beer; 45 độ, ánh warm, background gọn.", "Generic weekly promo"),
        ("[ ]", "B", "Top-down food spread", "2-4 món + 2 ly beer; bố cục bàn như khách share; chừa góc trống.", "Carousel/menu promo"),
        ("[ ]", "B", "Dip/sauce action", "Tay dip wings/fries vào sauce; lấy motion tự nhiên, sauce không bắn bẩn.", "Reel/story detail"),
        ("[ ]", "B", "First-order table", "Một ly beer đầu tiên + món free/bonus bên cạnh; không cần hiện hóa đơn rõ thông tin cá nhân.", "First-order promo visual"),
        ("[ ]", "B", "Food pass / serving", "Nhân viên đặt plate xuống bàn, beer trong foreground.", "Lifestyle/service"),
        ("[ ]", "C", "Ingredient detail", "Sauce, garnish, steam, grill/texture nếu bếp cho phép.", "Texture/secondary assets"),
        ("[ ]", "C", "Clean plate isolated", "Mỗi món riêng trên nền đơn giản, chụp 45 độ và overhead.", "Menu/product library"),
        ("[ ]", "C", "Before/after table", "Bàn vừa đặt món và bàn đang ăn vui vẻ; giữ sạch, không bừa.", "Social storytelling"),
    ]

    promo_rows = [
        ("[ ]", "A", "Monday Flight Club hero", "Khay Steersman Flights làm trung tâm, có 1 frame chừa trống bên trái cho '25% off'.", "Normal 200k / special 150k"),
        ("[ ]", "A", "Monday value detail", "Close-up flight tray + tay cầm 1 taster; không cần text giá trong ảnh.", "Poster detail crop"),
        ("[ ]", "A", "Tuesday beer + taster wings", "Ly beer đầu tiên cạnh đúng 2-piece wings; có bản không tay và bản có tay lấy món.", "First beer + free wings"),
        ("[ ]", "A", "Tuesday restriction visual", "Ảnh một order đầu tiên trên bàn: 1 beer + wings; tránh nhiều ly gây hiểu sai.", "Only valid for first order"),
        ("[ ]", "A", "Wednesday ladies hero", "Nhóm bạn nữ cụng craft beer/hard soda taster; biểu cảm vui, ánh sáng đẹp.", "Ladies' Night"),
        ("[ ]", "A", "Wednesday free taster", "Bartender đưa taster cho khách nữ tại bar; focus vào ly và tay trao.", "First Craft Beer/Hard Soda Taster free"),
        ("[ ]", "B", "Thursday flexible beer hero", "Một product beer hero có khoảng trống lớn; không gắn concept quá cụ thể.", "Dùng khi promo Thursday chốt copy"),
        ("[ ]", "B", "Friday nightlife energy", "Bạn bè tại bàn/quầy, cheers, ánh bar nhiều năng lượng hơn; tránh quá đông/ồn trong khung.", "Flexible Friday promo"),
        ("[ ]", "B", "Saturday group table", "Bàn nhóm 4-6 người với beer + food spread; chụp dọc 9:16 và ngang 16:9.", "Weekend/social crowd"),
        ("[ ]", "A", "Sunday shooter lineup", "3-6 shooter glasses thẳng hàng, màu đẹp, có negative space phía trên.", "Sunday Shooters"),
        ("[ ]", "A", "Sunday pour/action", "Bartender rót shooter hoặc đặt shooter cạnh first order.", "Free shooter upon first order"),
        ("[ ]", "B", "Sunday combo table", "Một beer/order đầu tiên + shooter miễn phí cạnh nhau; không quá nhiều món phụ.", "100k value / first order"),
    ]

    people_rows = [
        ("[ ]", "A", "Cheers close-up", "Ly cụng gần camera, mặt người blur nhẹ; đảm bảo bia không đổ và label/foam đẹp.", "Social hero"),
        ("[ ]", "A", "Friends at bar", "2-4 người nói chuyện/cười tại quầy; ánh sáng tự nhiên, không pose cứng.", "Lifestyle background"),
        ("[ ]", "B", "Bartender portrait/action", "Bartender rót beer, garnish, chuẩn bị shooter; lấy cả half-body và close-up tay.", "Trust/service asset"),
        ("[ ]", "B", "Hand-off moment", "Nhân viên đưa beer/food cho khách; focus tay + sản phẩm.", "Hospitality story"),
        ("[ ]", "B", "First sip reaction", "Khách nâng ly uống ngụm đầu tiên, biểu cảm tự nhiên.", "Product enjoyment"),
        ("[ ]", "C", "Walking-in / arrival", "Khách bước vào hoặc ngồi xuống bàn; có signage/ambience nếu được.", "Event/story opener"),
        ("[ ]", "C", "Phone-friendly vertical", "Một vài cảnh người + sản phẩm quay/chụp dọc rõ chủ thể.", "Story/Reels cover"),
    ]

    qa_rows = [
        ("[ ]", "A", "Check đủ promo chính", "Monday, Tuesday, Wednesday, Sunday mỗi promo có ít nhất 3 ảnh usable: hero, detail, lifestyle.", "Không thiếu day hero"),
        ("[ ]", "A", "Check orientation", "Mỗi cảnh A có 9:16 và 4:5 riêng, không chỉ crop tạm từ ảnh ngang.", "Social ready"),
        ("[ ]", "A", "Check sharpness", "Zoom kiểm tra label, foam, food texture, mặt/tay không out nét ở ảnh hero.", "Tránh retake sau"),
        ("[ ]", "A", "Check background clutter", "Loại ly bẩn, khăn giấy rối, hóa đơn lộ thông tin, túi/rác/cáp sạc.", "Design sạch"),
        ("[ ]", "A", "Check permissions", "Khách/nhân viên xuất hiện rõ mặt đã đồng ý dùng hình marketing.", "An toàn truyền thông"),
        ("[ ]", "B", "Check color consistency", "Ảnh không bị xanh/đỏ quá mạnh; có gray/white reference nếu cần.", "Dễ hậu kỳ batch"),
        ("[ ]", "B", "Check negative space", "Ít nhất 1 frame cho mỗi promo có vùng tối/trống đủ đặt text.", "Poster copy"),
        ("[ ]", "B", "Check file naming", "Tách folder: 01_Venue, 02_Product, 03_Food, 04_Promo_Days, 05_Lifestyle, 06_Selects.", "Dễ bàn giao"),
        ("[ ]", "C", "Check backup", "Copy vào 2 nơi trước khi rời set; giữ RAW gốc.", "Không mất asset"),
    ]

    specs = [
        ("Feed poster", "4:5 vertical", "1080x1350 hoặc cao hơn", "Chừa text zone 30-40%, chủ thể không sát mép."),
        ("Story/Reels cover", "9:16 vertical", "1080x1920 hoặc cao hơn", "Chừa top/bottom cho UI; tránh đặt chủ thể sát đáy."),
        ("Square carousel", "1:1", "1080x1080 hoặc cao hơn", "Chủ thể center-safe; có bản crop rộng."),
        ("Website/banner", "16:9 horizontal", "1920x1080 hoặc cao hơn", "Có khoảng trống bên trái/phải cho headline."),
        ("Product library", "Front + 3/4", "RAW + JPG", "Label rõ, nền sạch, có thể tách nền nếu cần."),
    ]

    folder_rows = [
        ("01_Venue", "Không gian quán, exterior, bar, texture, background trống."),
        ("02_Product_Beer", "Lon/chai/ly/flight/hard soda; từng SKU và lineup."),
        ("03_Food", "Wings, món ăn riêng, food spread, pairing với beer."),
        ("04_Promo_Days", "Monday, Tuesday, Wednesday, Thu-Fri-Sat flexible, Sunday."),
        ("05_Lifestyle_Action", "Cheers, bartender, serving, first sip, nhóm bạn."),
        ("06_Selects", "Ảnh đã chọn nhanh để designer bắt tay vào design ngay."),
    ]

    return {
        "quick": quick_rows,
        "setup": setup_rows,
        "venue": venue_rows,
        "product": product_rows,
        "food": food_rows,
        "promo": promo_rows,
        "people": people_rows,
        "qa": qa_rows,
        "specs": specs,
        "folders": folder_rows,
    }


def build():
    doc = Document()
    configure_styles(doc)
    add_cover(doc)

    data = content()

    add_heading(doc, "1. Shot ưu tiên nếu thời gian gấp", level=1)
    add_body(
        doc,
        "Tick các shot A trước. Khi đủ A, chuyển sang B/C để designer có thêm biến thể cho carousel, story và poster tuần.",
    )
    add_checklist_table(doc, "Quick capture list", data["quick"])

    add_heading(doc, "2. Quy cách ảnh để fit design", level=1)
    add_simple_table(
        doc,
        ["Mục đích", "Tỉ lệ cần chụp", "Kích thước gợi ý", "Lưu ý bắt buộc"],
        data["specs"],
        [1760, 1640, 1760, 4200],
        header_fill=BRAND_AMBER,
    )
    add_checklist_table(doc, "Setup và design safety", data["setup"])

    add_heading(doc, "3. Checklist chi tiết theo nhóm cảnh", level=1)
    add_checklist_table(doc, "Không gian quán / ambience", data["venue"])
    add_checklist_table(doc, "Beer product / flight / hard soda", data["product"])
    add_checklist_table(doc, "Food, wings và beer pairing", data["food"])
    add_checklist_table(doc, "Promo theo ngày trong tuần", data["promo"])
    add_checklist_table(doc, "Lifestyle, action và con người", data["people"])

    add_heading(doc, "4. QA trước khi wrap", level=1)
    add_checklist_table(doc, "Final check tại set chụp", data["qa"])

    add_heading(doc, "5. Folder bàn giao ảnh", level=1)
    add_simple_table(
        doc,
        ["Folder", "Nội dung"],
        data["folders"],
        [2100, 7260],
        header_fill=BRAND_DARK,
    )

    add_note_box(
        doc,
        "Ghi chú cho photographer",
        "Ưu tiên ảnh có cảm giác thật của quán: ánh đèn ấm, beer nhìn ngon, đồ ăn vừa ra món, người vui tự nhiên. Đừng cố nhét chữ promo vào ảnh gốc; ảnh càng sạch thì thiết kế weekly promotion càng linh hoạt.",
    )

    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.core_properties.title = "Steerman Weekly Promotion Photoshoot Checklist"
    doc.core_properties.subject = "Checklist shot list cho weekly promotion"
    doc.core_properties.keywords = "Steerman, photoshoot, weekly promotion, beer, food, checklist"
    doc.core_properties.comments = "Generated for Steerman photoshoot planning."
    doc.save(OUT)
    print(OUT)


if __name__ == "__main__":
    build()
