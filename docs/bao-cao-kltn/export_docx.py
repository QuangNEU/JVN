"""Export JVN graduation thesis Markdown files to a formatted A4 Word (.docx) document.

Features:
- Standard Vietnamese thesis A4 layout (Times New Roman 13pt, 1.5 line spacing, 3.5cm left margin)
- Real Word Heading 1/2/3 styles for Navigation Pane support
- Clickable MỤC LỤC (Table of Contents), DANH MỤC BẢNG, and DANH MỤC HÌNH with
  internal bookmark hyperlinks, dotted tab leaders, and auto-updating PAGEREF page numbers
- Auto-embedded high-resolution PNG diagrams rendered from Mermaid blocks
- Auto-update fields flag enabled in Word settings.xml

Usage:
    ..\\..\\jvn-server\\venv\\Scripts\\python.exe export_docx.py
"""

from __future__ import annotations

import re
from pathlib import Path
from PIL import Image
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

BASE_DIR = Path(__file__).resolve().parent
IMAGES_DIR = BASE_DIR / "images"
CHAPTER_FILES = [
    "00-phan-mo-dau.md",
    "01-chuong-1-tong-quan.md",
    "02-chuong-2-phan-tich-yeu-cau.md",
    "03-chuong-3-thiet-ke-he-thong.md",
    "04-chuong-4-trien-khai.md",
    "05-chuong-5-kiem-thu-danh-gia.md",
    "06-ket-luan-tltk-phu-luc.md",
]
OUTPUT_FILE = BASE_DIR / "Bao-cao-KLTN-JVN.docx"

PAGE_BREAK_H1_PREFIXES = (
    "MỤC LỤC",
    "NHẬN XÉT",
    "LỜI CAM ĐOAN",
    "LỜI CẢM ƠN",
    "DANH MỤC",
    "MỞ ĐẦU",
    "CHƯƠNG ",
    "KẾT LUẬN",
    "TÀI LIỆU THAM KHẢO",
    "PHỤ LỤC",
)

INLINE_TOKEN_RE = re.compile(
    r"(\*\*[^*]+\*\*|`[^`]+`|\*[^*]+\*|\$[^$]+\$)"
)


def strip_markdown_inline(text: str) -> str:
    text = re.sub(r"\*\*([^*]+)\*\*", r"\1", text)
    text = re.sub(r"`([^`]+)`", r"\1", text)
    text = re.sub(r"\*([^*]+)\*", r"\1", text)
    text = re.sub(r"\$([^$]+)\$", r"\1", text)
    return text.strip()


def set_cell_shading(cell, fill_hex: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_paragraph_shading(paragraph, fill_hex: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    paragraph._p.get_or_add_pPr().append(shading)


def set_table_borders(table, color: str = "999999", sz: str = "4") -> None:
    tbl_pr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f"</w:tblBorders>"
    )
    tbl_pr.append(borders)


def enable_update_fields_on_open(doc: Document) -> None:
    settings_el = doc.settings.element
    update_fields = OxmlElement("w:updateFields")
    update_fields.set(qn("w:val"), "true")
    settings_el.append(update_fields)


def add_page_number_footer(section) -> None:
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    run.font.name = "Times New Roman"
    run.font.size = Pt(11)

    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr_text = OxmlElement("w:instrText")
    instr_text.set(qn("xml:space"), "preserve")
    instr_text.text = "PAGE"
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")

    run._r.append(fld_begin)
    run._r.append(instr_text)
    run._r.append(fld_end)


class BookmarkCounter:
    def __init__(self) -> None:
        self.val = 1

    def next_id(self) -> str:
        cur = str(self.val)
        self.val += 1
        return cur


def add_bookmark(paragraph, name: str, bm_counter: BookmarkCounter) -> None:
    bm_id = bm_counter.next_id()
    bm_start = OxmlElement("w:bookmarkStart")
    bm_start.set(qn("w:id"), bm_id)
    bm_start.set(qn("w:name"), name)

    bm_end = OxmlElement("w:bookmarkEnd")
    bm_end.set(qn("w:id"), bm_id)

    p_el = paragraph._p
    # Insert bookmarkStart right after pPr (if present) or at index 0
    insert_idx = 1 if len(p_el) > 0 and p_el[0].tag == qn("w:pPr") else 0
    p_el.insert(insert_idx, bm_start)
    p_el.append(bm_end)


def make_run_element(text: str, size_pt: float = 12.0, bold: bool = False, italic: bool = False, color_hex: str = "000000") -> OxmlElement:
    r = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")

    rFonts = OxmlElement("w:rFonts")
    rFonts.set(qn("w:ascii"), "Times New Roman")
    rFonts.set(qn("w:hAnsi"), "Times New Roman")
    rFonts.set(qn("w:cs"), "Times New Roman")
    rPr.append(rFonts)

    if bold:
        rPr.append(OxmlElement("w:b"))
    if italic:
        rPr.append(OxmlElement("w:i"))

    color = OxmlElement("w:color")
    color.set(qn("w:val"), color_hex)
    rPr.append(color)

    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), str(int(size_pt * 2)))
    rPr.append(sz)

    szCs = OxmlElement("w:szCs")
    szCs.set(qn("w:val"), str(int(size_pt * 2)))
    rPr.append(szCs)

    r.append(rPr)

    if text == "\t":
        r.append(OxmlElement("w:tab"))
    else:
        t = OxmlElement("w:t")
        t.set(qn("xml:space"), "preserve")
        t.text = text
        r.append(t)
    return r


def add_hyperlink_toc_entry(
    doc: Document,
    label: str,
    anchor: str,
    indent_cm: float = 0.0,
    bold: bool = False,
    italic: bool = False,
    size_pt: float = 12.0,
) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(indent_cm)
    p.paragraph_format.space_before = Pt(2 if bold else 1)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.25
    # Printable width = 21.0 - 3.5 - 2.5 = 15.0 cm (NEU FIT standard)
    p.paragraph_format.tab_stops.add_tab_stop(
        Cm(15.0), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS
    )

    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("w:anchor"), anchor)
    hyperlink.set(qn("w:history"), "1")

    # Entry text
    hyperlink.append(make_run_element(label, size_pt=size_pt, bold=bold, italic=italic))
    # Dotted tab leader
    hyperlink.append(make_run_element("\t", size_pt=size_pt, bold=bold))

    # PAGEREF field inside hyperlink so clicking either text or page number jumps to target
    r_begin = OxmlElement("w:r")
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    r_begin.append(fld_begin)
    hyperlink.append(r_begin)

    r_instr = OxmlElement("w:r")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = f" PAGEREF {anchor} \\h "
    r_instr.append(instr)
    hyperlink.append(r_instr)

    r_sep = OxmlElement("w:r")
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    r_sep.append(fld_sep)
    hyperlink.append(r_sep)

    # Placeholder shown until Word refreshes fields on open / F9
    hyperlink.append(make_run_element("...", size_pt=size_pt, bold=bold))

    r_end = OxmlElement("w:r")
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    r_end.append(fld_end)
    hyperlink.append(r_end)

    p._p.append(hyperlink)


def add_inline_runs(
    paragraph,
    text: str,
    base_size: float = 13.0,
    base_bold: bool = False,
    base_italic: bool = False,
) -> None:
    pos = 0
    for match in INLINE_TOKEN_RE.finditer(text):
        if match.start() > pos:
            r = paragraph.add_run(text[pos : match.start()])
            r.font.name = "Times New Roman"
            r.font.size = Pt(base_size)
            r.bold = base_bold
            r.italic = base_italic
        tok = match.group(0)
        if tok.startswith("**") and tok.endswith("**"):
            r = paragraph.add_run(tok[2:-2])
            r.font.name = "Times New Roman"
            r.font.size = Pt(base_size)
            r.bold = True
            r.italic = base_italic
        elif tok.startswith("`") and tok.endswith("`"):
            r = paragraph.add_run(tok[1:-1])
            r.font.name = "Consolas"
            r.font.size = Pt(max(base_size - 2.0, 9.5))
            r.bold = base_bold
        elif tok.startswith("*") and tok.endswith("*"):
            r = paragraph.add_run(tok[1:-1])
            r.font.name = "Times New Roman"
            r.font.size = Pt(base_size)
            r.bold = base_bold
            r.italic = True
        elif tok.startswith("$") and tok.endswith("$"):
            r = paragraph.add_run(tok[1:-1])
            r.font.name = "Cambria Math"
            r.font.size = Pt(base_size)
            r.italic = True
        pos = match.end()

    if pos < len(text):
        r = paragraph.add_run(text[pos:])
        r.font.name = "Times New Roman"
        r.font.size = Pt(base_size)
        r.bold = base_bold
        r.italic = base_italic


def setup_document() -> Document:
    doc = Document()
    enable_update_fields_on_open(doc)

    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.left_margin = Cm(3.5)
    section.right_margin = Cm(2.5)
    section.top_margin = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    add_page_number_footer(section)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(13)
    normal.font.color.rgb = RGBColor(0x00, 0x00, 0x00)
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    normal.paragraph_format.line_spacing = 1.3
    normal.paragraph_format.space_before = Pt(6)
    normal.paragraph_format.space_after = Pt(0)

    for style_name, size_pt, bold, italic in [
        ("Heading 1", 18.0, True, False),
        ("Heading 2", 13.0, True, False),
        ("Heading 3", 13.0, True, False),
    ]:
        st = doc.styles[style_name]
        st.font.name = "Times New Roman"
        st.font.size = Pt(size_pt)
        st.font.bold = bold
        st.font.italic = italic
        st.font.color.rgb = RGBColor(0x00, 0x00, 0x00)

    return doc


def scan_document_structure() -> tuple[list[dict], list[dict], list[dict]]:
    """First pass: collect all headings, table captions, and figure captions with stable bookmark IDs."""
    headings: list[dict] = []
    tables: list[dict] = []
    figures: list[dict] = []

    h_idx = 0
    for fname in CHAPTER_FILES:
        lines = (BASE_DIR / fname).read_text(encoding="utf-8").splitlines()
        in_code = False
        in_center = False
        for line in lines:
            stripped = line.strip()
            if stripped.startswith("```"):
                in_code = not in_code
                continue
            if in_code:
                continue
            if stripped.startswith("<div") and "center" in stripped:
                in_center = True
                continue
            if stripped == "</div>":
                in_center = False
                continue

            # Skip cover page titles inside <div align="center">
            if in_center:
                continue

            if stripped.startswith("# "):
                title = strip_markdown_inline(stripped[2:])
                h_idx += 1
                headings.append({"level": 1, "title": title, "anchor": f"sec_{h_idx}", "file": fname})
            elif stripped.startswith("## "):
                title = strip_markdown_inline(stripped[3:])
                h_idx += 1
                headings.append({"level": 2, "title": title, "anchor": f"sec_{h_idx}", "file": fname})
            elif stripped.startswith("### "):
                title = strip_markdown_inline(stripped[4:])
                h_idx += 1
                headings.append({"level": 3, "title": title, "anchor": f"sec_{h_idx}", "file": fname})
            elif stripped.startswith("*Bảng ") and stripped.endswith("*"):
                cap = strip_markdown_inline(stripped[1:-1])
                m = re.match(r"Bảng\s+([\d.]+)", cap)
                anchor = f"bang_{m.group(1).replace('.', '_')}" if m else f"bang_{len(tables)+1}"
                tables.append({"title": cap, "anchor": anchor})
            elif stripped.startswith("*Hình ") and stripped.endswith("*"):
                cap = strip_markdown_inline(stripped[1:-1])
                m = re.match(r"Hình\s+([\d.]+)", cap)
                anchor = f"hinh_{m.group(1).replace('.', '_')}" if m else f"hinh_{len(figures)+1}"
                figures.append({"title": cap, "anchor": anchor})

    return headings, tables, figures


def parse_table_block(lines: list[str]) -> list[list[str]]:
    rows = []
    for idx, raw in enumerate(lines):
        stripped = raw.strip().strip("|")
        cells = [c.strip().replace(r"\|", "|") for c in re.split(r"(?<!\\)\|", stripped)]
        if idx == 1 and all(re.fullmatch(r":?-{2,}:?", c.replace(" ", "")) for c in cells):
            continue
        rows.append(cells)
    return rows


def render_table(doc: Document, rows: list[list[str]]) -> None:
    if not rows:
        return
    num_cols = max(len(r) for r in rows)
    table = doc.add_table(rows=len(rows), cols=num_cols)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(table)

    for r_idx, row_data in enumerate(rows):
        row = table.rows[r_idx]
        for c_idx in range(num_cols):
            cell = row.cells[c_idx]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            text = row_data[c_idx] if c_idx < len(row_data) else ""
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.line_spacing = 1.15
            p.paragraph_format.first_line_indent = Cm(0)
            if r_idx == 0:
                set_cell_shading(cell, "E5E7EB")
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                add_inline_runs(p, text, base_size=11.0, base_bold=True)
            else:
                plain_cell = strip_markdown_inline(text)
                is_short_num = len(plain_cell) <= 10 and any(ch.isdigit() for ch in plain_cell)
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER if is_short_num else WD_ALIGN_PARAGRAPH.LEFT
                add_inline_runs(p, text, base_size=11.0)

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_before = Pt(0)
    spacer.paragraph_format.space_after = Pt(4)


def render_image_file(doc: Document, img_path: Path) -> bool:
    if not img_path.exists():
        return False
    with Image.open(img_path) as img:
        w_px, h_px = img.size
    max_w_cm = 15.0
    max_h_cm = 19.5
    aspect = h_px / max(w_px, 1)
    width_cm = max_w_cm
    if width_cm * aspect > max_h_cm:
        width_cm = max_h_cm / aspect

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    run = p.add_run()
    run.add_picture(str(img_path), width=Cm(width_cm))
    return True


def render_mermaid_image(doc: Document, fig_num: str, code_lines: list[str]) -> None:
    img_path = IMAGES_DIR / f"hinh-{fig_num.replace('.', '-')}.png"
    if render_image_file(doc, img_path):
        return

    render_code_block(doc, "mermaid", code_lines)


def render_code_block(doc: Document, lang: str, code_lines: list[str]) -> None:
    if lang == "mermaid":
        label = doc.add_paragraph()
        label.paragraph_format.space_before = Pt(4)
        label.paragraph_format.space_after = Pt(2)
        r = label.add_run("[Sơ đồ Mermaid - dùng mermaid.live hoặc Mermaid CLI để xuất ảnh dán vào vị trí này]")
        r.font.name = "Times New Roman"
        r.font.size = Pt(10.5)
        r.italic = True
        r.font.color.rgb = RGBColor(0x1D, 0x4E, 0xD8)

    bg_hex = "EFF6FF" if lang == "mermaid" else "F3F4F6"
    font_size = Pt(8.5 if lang in ("mermaid", "text") else 9.0)
    for idx, code_line in enumerate(code_lines):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.left_indent = Cm(0.2)
        p.paragraph_format.right_indent = Cm(0.2)
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.space_before = Pt(4 if idx == 0 else 0)
        p.paragraph_format.space_after = Pt(6 if idx == len(code_lines) - 1 else 0)
        p.paragraph_format.line_spacing = 1.05
        if idx < len(code_lines) - 1:
            p.paragraph_format.keep_with_next = True
        set_paragraph_shading(p, bg_hex)

        run = p.add_run(code_line if code_line else " ")
        run.font.name = "Consolas"
        run.font.size = font_size


def render_toc_page(doc: Document, headings: list[dict]) -> None:
    doc.add_page_break()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(12)
    add_inline_runs(p, "MỤC LỤC", base_size=16.0, base_bold=True)

    for item in headings:
        lvl = item["level"]
        if lvl == 1:
            add_hyperlink_toc_entry(doc, item["title"], item["anchor"], indent_cm=0.0, bold=True, size_pt=12.5)
        elif lvl == 2:
            add_hyperlink_toc_entry(doc, item["title"], item["anchor"], indent_cm=0.5, bold=False, size_pt=12.0)
        else:
            add_hyperlink_toc_entry(doc, item["title"], item["anchor"], indent_cm=1.0, bold=False, italic=False, size_pt=11.5)


def render_list_entries(doc: Document, entries: list[dict]) -> None:
    for item in entries:
        add_hyperlink_toc_entry(doc, item["title"], item["anchor"], indent_cm=0.0, bold=False, size_pt=12.0)


def render_markdown(
    doc: Document,
    text: str,
    fname: str,
    state: dict,
    headings: list[dict],
    tables: list[dict],
    figures: list[dict],
    bm_counter: BookmarkCounter,
) -> None:
    lines = text.splitlines()
    i = 0
    in_center = False
    skip_next_table = False

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        if stripped.startswith("<!--") and stripped.endswith("-->"):
            i += 1
            continue

        if stripped.startswith("<div") and "center" in stripped:
            in_center = True
            i += 1
            continue

        if stripped == "</div>":
            in_center = False
            i += 1
            continue

        if stripped == "---":
            i += 1
            continue

        # Code or Mermaid fenced block
        if stripped.startswith("```"):
            lang = stripped[3:].strip().lower()
            i += 1
            code_lines = []
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1
            if lang == "mermaid":
                fig_num = ""
                j = i
                while j < len(lines) and not lines[j].strip():
                    j += 1
                if j < len(lines):
                    cap_m = re.match(r"^\*Hình\s+([\d.]+)\.", lines[j].strip())
                    if cap_m:
                        fig_num = cap_m.group(1)
                if fig_num:
                    render_mermaid_image(doc, fig_num, code_lines)
                else:
                    render_code_block(doc, lang, code_lines)
            else:
                render_code_block(doc, lang, code_lines)
            continue

        # Display math block $$...$$
        if stripped.startswith("$$") and stripped.endswith("$$") and len(stripped) > 4:
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.space_after = Pt(6)
            r = p.add_run(stripped[2:-2].strip())
            r.font.name = "Cambria Math"
            r.font.size = Pt(12)
            r.italic = True
            i += 1
            continue

        # Markdown table
        if stripped.startswith("|") and "|" in stripped[1:]:
            table_lines = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                table_lines.append(lines[i])
                i += 1
            if skip_next_table:
                skip_next_table = False
                continue
            rows = parse_table_block(table_lines)
            render_table(doc, rows)
            continue

        # Headings
        if stripped.startswith("# "):
            raw_title = stripped[2:].strip()
            plain_title = strip_markdown_inline(raw_title)

            if in_center:
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.space_before = Pt(10)
                p.paragraph_format.space_after = Pt(8)
                add_inline_runs(p, raw_title, base_size=18.0, base_bold=True)
                i += 1
                continue

            # Insert MỤC LỤC right before LỜI CAM ĐOAN
            if plain_title.upper() == "LỜI CAM ĐOAN" and not state["toc_inserted"]:
                render_toc_page(doc, headings)
                state["toc_inserted"] = True

            if any(plain_title.upper().startswith(prefix) for prefix in PAGE_BREAK_H1_PREFIXES):
                doc.add_page_break()

            state["h_cursor"] += 1
            anchor = f"sec_{state['h_cursor']}"

            p = doc.add_paragraph(style="Heading 1")
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(12)
            p.paragraph_format.keep_with_next = True
            add_inline_runs(p, raw_title.upper(), base_size=18.0, base_bold=True)
            add_bookmark(p, anchor, bm_counter)

            # Replace static DANH MỤC BẢNG / DANH MỤC HÌNH markdown tables with clickable hyperlinked lists
            if plain_title.upper() == "DANH MỤC BẢNG":
                render_list_entries(doc, tables)
                skip_next_table = True
            elif plain_title.upper() == "DANH MỤC HÌNH":
                render_list_entries(doc, figures)
                skip_next_table = True

            i += 1
            continue

        if stripped.startswith("## "):
            raw_title = stripped[3:].strip()
            if in_center:
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.space_before = Pt(6)
                p.paragraph_format.space_after = Pt(12)
                add_inline_runs(p, raw_title, base_size=15.0, base_bold=True)
                i += 1
                continue

            state["h_cursor"] += 1
            anchor = f"sec_{state['h_cursor']}"
            p = doc.add_paragraph(style="Heading 2")
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.keep_with_next = True
            add_inline_runs(p, raw_title, base_size=13.0, base_bold=True)
            add_bookmark(p, anchor, bm_counter)
            i += 1
            continue

        if stripped.startswith("### "):
            raw_title = stripped[4:].strip()
            state["h_cursor"] += 1
            anchor = f"sec_{state['h_cursor']}"
            p = doc.add_paragraph(style="Heading 3")
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.keep_with_next = True
            add_inline_runs(p, raw_title, base_size=13.0, base_bold=True, base_italic=False)
            add_bookmark(p, anchor, bm_counter)
            i += 1
            continue

        # Standard markdown image ![alt](path)
        img_match = re.match(r"^!\[[^\]]*\]\(([^)]+)\)$", stripped)
        if img_match:
            rel_path = img_match.group(1).strip()
            img_path = (BASE_DIR / rel_path) if not Path(rel_path).is_absolute() else Path(rel_path)
            if render_image_file(doc, img_path):
                i += 1
                continue

        # Blockquote (image placeholders — auto-embeds images/hinh-X-Y.png if present!)
        if stripped.startswith("> "):
            j = i + 1
            while j < len(lines) and not lines[j].strip():
                j += 1
            fig_num = ""
            if j < len(lines):
                cap_m = re.match(r"^\*Hình\s+([\d.]+)\.", lines[j].strip())
                if cap_m:
                    fig_num = cap_m.group(1)
            if fig_num and render_image_file(doc, IMAGES_DIR / f"hinh-{fig_num.replace('.', '-')}.png"):
                i += 1
                continue

            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.left_indent = Cm(1.0)
            p.paragraph_format.right_indent = Cm(1.0)
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.keep_with_next = True
            set_paragraph_shading(p, "FEF3C7")
            add_inline_runs(p, stripped[2:].strip(), base_size=11.5, base_italic=True)
            i += 1
            continue

        # Bullet list
        if stripped.startswith("- "):
            p = doc.add_paragraph(style="List Bullet")
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.line_spacing = 1.3
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(0)
            add_inline_runs(p, stripped[2:].strip(), base_size=13.0)
            i += 1
            continue

        # Numbered list
        num_match = re.match(r"^(\d+)\.\s+(.*)$", stripped)
        if num_match:
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.left_indent = Cm(0.75)
            p.paragraph_format.first_line_indent = Cm(-0.75)
            p.paragraph_format.line_spacing = 1.3
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(0)
            add_inline_runs(p, f"{num_match.group(1)}. {num_match.group(2)}", base_size=13.0)
            i += 1
            continue

        # Table/Figure captions (*Bảng ...* or *Hình ...*)
        if (stripped.startswith("*Bảng ") or stripped.startswith("*Hình ")) and stripped.endswith("*"):
            raw_cap = stripped[1:-1]
            plain_cap = strip_markdown_inline(raw_cap)
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.space_after = Pt(6)
            if stripped.startswith("*Bảng "):
                p.paragraph_format.keep_with_next = True
                m = re.match(r"Bảng\s+([\d.]+)", plain_cap)
                anchor = f"bang_{m.group(1).replace('.', '_')}" if m else None
            else:
                m = re.match(r"Hình\s+([\d.]+)", plain_cap)
                anchor = f"hinh_{m.group(1).replace('.', '_')}" if m else None

            add_inline_runs(p, raw_cap, base_size=12.0, base_italic=True)
            if anchor:
                add_bookmark(p, anchor, bm_counter)
            i += 1
            continue

        # Normal paragraph
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if in_center else WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.3
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(0)
        if not in_center and not stripped.startswith("["):
            p.paragraph_format.first_line_indent = Cm(1.0)
        add_inline_runs(p, stripped, base_size=13.0)
        i += 1


def main() -> None:
    headings, tables, figures = scan_document_structure()
    doc = setup_document()
    bm_counter = BookmarkCounter()
    state = {"h_cursor": 0, "toc_inserted": False}

    for fname in CHAPTER_FILES:
        path = BASE_DIR / fname
        content = path.read_text(encoding="utf-8")
        render_markdown(doc, content, fname, state, headings, tables, figures, bm_counter)

    from datetime import datetime
    target = None
    for candidate in (
        OUTPUT_FILE,
        BASE_DIR / "Bao-cao-KLTN-JVN-final.docx",
        BASE_DIR / "Bao-cao-KLTN-JVN-v2.docx",
        BASE_DIR / f"Bao-cao-KLTN-JVN-{datetime.now().strftime('%H%M%S')}.docx",
    ):
        try:
            doc.save(candidate)
            target = candidate
            break
        except PermissionError:
            continue

    print(
        f"Exported successfully: {target} ({target.stat().st_size:,} bytes) | "
        f"TOC headings: {len(headings)}, Tables: {len(tables)}, Figures: {len(figures)}"
    )


if __name__ == "__main__":
    main()
