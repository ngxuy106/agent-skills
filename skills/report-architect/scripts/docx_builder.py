"""
Report DOCX Builder Engine v2.1.
Standard formal Vietnamese university & enterprise report defaults:
- Font: Times New Roman 14 pt (with full EastAsia/CS XML binding)
- Paper & Margins: A4 (21.0 x 29.7 cm), Left 3.0 cm, Right 2.0 cm, Top 2.0 cm, Bottom 2.0 cm
- Spacing & Alignment: 1.3 line spacing, Justified prose, clean monochrome black/gray palette
- Features: Word Heading 1-3 styles, auto TOC, Header/Footer page numbers, code blocks,
  grid-bordered print-friendly tables, callouts, images, and reference lists.
"""

import os
import re
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

# Kept exported for backward compatibility; monochrome formal palette
COLOR_PRIMARY = RGBColor(0, 0, 0)         # Pure Black
COLOR_SECONDARY = RGBColor(51, 51, 51)    # Dark Charcoal (#333333)
COLOR_TEXT = RGBColor(0, 0, 0)            # Pure Black
COLOR_ACCENT = RGBColor(31, 41, 55)       # Neutral Dark Slate (#1F2937)


def set_cell_background(cell, fill_hex: str):
    """Sets the background fill color of a table cell."""
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tc_pr.append(shd)


def set_cell_margins(cell, top=100, bottom=100, left=140, right=140):
    """Sets cell padding in dxa (1 dxa = 1/20 pt)."""
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = parse_xml(f'''
        <w:tcMar {nsdecls("w")}>
            <w:top w:w="{top}" w:type="dxa"/>
            <w:bottom w:w="{bottom}" w:type="dxa"/>
            <w:left w:w="{left}" w:type="dxa"/>
            <w:right w:w="{right}" w:type="dxa"/>
        </w:tcMar>
    ''')
    tc_pr.append(tc_mar)


def _set_cell_borders(cell, color_hex: str = "808080", sz: str = "4"):
    """Applies clean thin borders to all four edges of a table cell."""
    tc_pr = cell._tc.get_or_add_tcPr()
    borders = parse_xml(f'''
        <w:tcBorders {nsdecls("w")}>
            <w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color_hex}"/>
            <w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color_hex}"/>
            <w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color_hex}"/>
            <w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{color_hex}"/>
        </w:tcBorders>
    ''')
    tc_pr.append(borders)


def _bind_rfonts(style_or_run, font_name: str):
    """Binds ascii, hAnsi, cs, and eastAsia font attributes so Word renders Vietnamese cleanly."""
    r_pr = style_or_run._element.get_or_add_rPr()
    r_fonts = r_pr.find(qn("w:rFonts"))
    if r_fonts is None:
        r_fonts = OxmlElement("w:rFonts")
        r_pr.insert(0, r_fonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        r_fonts.set(qn(attr), font_name)


def _append_field_simple(paragraph, instr: str, font_name: str, font_size_pt: float, color: RGBColor):
    """Appends a styled Word fldSimple XML element (e.g. PAGE, NUMPAGES)."""
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), instr)
    run = OxmlElement("w:r")
    r_pr = OxmlElement("w:rPr")
    r_fonts = OxmlElement("w:rFonts")
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        r_fonts.set(qn(attr), font_name)
    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), str(int(font_size_pt * 2)))
    col = OxmlElement("w:color")
    col.set(qn("w:val"), str(color))
    r_pr.append(r_fonts)
    r_pr.append(sz)
    r_pr.append(col)
    run.append(r_pr)
    txt = OxmlElement("w:t")
    txt.text = "1"
    run.append(txt)
    fld.append(run)
    paragraph._p.append(fld)


class ReportBuilder:
    def __init__(self, font_name: str = "Times New Roman", font_size_pt: float = 14.0):
        self.doc = Document()
        self.font_name = font_name
        self.font_size_pt = font_size_pt
        self._setup_page()

    def _setup_page(self):
        """Sets A4 dimensions, standard 3.0/2.0/2.0/2.0 cm margins, Normal and Heading 1-3 styles."""
        section = self.doc.sections[0]
        section.page_width = Cm(21.0)
        section.page_height = Cm(29.7)
        section.top_margin = Cm(2.0)
        section.bottom_margin = Cm(2.0)
        section.left_margin = Cm(3.0)
        section.right_margin = Cm(2.0)

        style = self.doc.styles["Normal"]
        style.font.name = self.font_name
        style.font.size = Pt(self.font_size_pt)
        style.font.color.rgb = COLOR_TEXT
        style.paragraph_format.line_spacing = 1.3
        style.paragraph_format.space_after = Pt(6)
        style.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        _bind_rfonts(style, self.font_name)

        heading_specs = [
            ("Heading 1", 16.0, True, False, COLOR_PRIMARY, 16, 6),
            ("Heading 2", 14.0, True, False, COLOR_PRIMARY, 12, 6),
            ("Heading 3", 14.0, True, True, COLOR_PRIMARY, 10, 4),
        ]
        for sname, size_pt, is_bold, is_italic, color, sb, sa in heading_specs:
            if sname in self.doc.styles:
                st = self.doc.styles[sname]
                st.font.name = self.font_name
                st.font.size = Pt(size_pt)
                st.font.bold = is_bold
                st.font.italic = is_italic
                st.font.color.rgb = color
                st.paragraph_format.space_before = Pt(sb)
                st.paragraph_format.space_after = Pt(sa)
                st.paragraph_format.keep_with_next = True
                _bind_rfonts(st, self.font_name)

    def enable_header_footer(self, header_text: str = "", show_page_numbers: bool = True):
        """Enables formal running header and centered page numbering (skips cover page)."""
        section = self.doc.sections[0]
        section.different_first_page_header_footer = True

        if header_text:
            hdr = section.header
            hp = hdr.paragraphs[0]
            hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            hp.paragraph_format.space_after = Pt(0)
            hr = hp.add_run(header_text)
            hr.font.name = self.font_name
            hr.font.size = Pt(11)
            hr.font.italic = True
            hr.font.color.rgb = COLOR_SECONDARY
            _bind_rfonts(hr, self.font_name)

        if show_page_numbers:
            ftr = section.footer
            fp = ftr.paragraphs[0]
            fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
            fp.paragraph_format.space_after = Pt(0)
            r_pre = fp.add_run("Trang ")
            r_pre.font.name = self.font_name
            r_pre.font.size = Pt(11)
            r_pre.font.color.rgb = COLOR_SECONDARY
            _bind_rfonts(r_pre, self.font_name)
            _append_field_simple(fp, "PAGE", self.font_name, 11, COLOR_SECONDARY)
            r_mid = fp.add_run(" / ")
            r_mid.font.name = self.font_name
            r_mid.font.size = Pt(11)
            r_mid.font.color.rgb = COLOR_SECONDARY
            _bind_rfonts(r_mid, self.font_name)
            _append_field_simple(fp, "NUMPAGES", self.font_name, 11, COLOR_SECONDARY)

    def add_cover_page(self, title: str, subtitle: str, author: str, org: str, date: str):
        """Builds a formal monochrome university/enterprise cover page and inserts a page break."""
        p_org = self.doc.add_paragraph()
        p_org.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_org.paragraph_format.space_before = Pt(18)
        p_org.paragraph_format.space_after = Pt(120)
        r_org = p_org.add_run(org.upper() if org else "")
        r_org.font.name = self.font_name
        r_org.font.size = Pt(13)
        r_org.font.bold = True
        r_org.font.color.rgb = COLOR_PRIMARY
        _bind_rfonts(r_org, self.font_name)

        p_title = self.doc.add_paragraph()
        p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_title.paragraph_format.space_after = Pt(14)
        r_title = p_title.add_run(title)
        r_title.font.name = self.font_name
        r_title.font.size = Pt(20)
        r_title.font.bold = True
        r_title.font.color.rgb = COLOR_PRIMARY
        _bind_rfonts(r_title, self.font_name)

        if subtitle:
            p_sub = self.doc.add_paragraph()
            p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_sub.paragraph_format.space_after = Pt(180)
            r_sub = p_sub.add_run(subtitle)
            r_sub.font.name = self.font_name
            r_sub.font.size = Pt(14)
            r_sub.font.italic = True
            r_sub.font.color.rgb = COLOR_SECONDARY
            _bind_rfonts(r_sub, self.font_name)
        else:
            p_spacer = self.doc.add_paragraph()
            p_spacer.paragraph_format.space_after = Pt(180)

        p_meta = self.doc.add_paragraph()
        p_meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
        meta_lines = [f"Người thực hiện: {author}", f"Thời gian: {date}"]
        for idx, line in enumerate(meta_lines):
            r = p_meta.add_run(line + ("\n" if idx < len(meta_lines) - 1 else ""))
            r.font.name = self.font_name
            r.font.size = Pt(13)
            r.font.color.rgb = COLOR_PRIMARY
            _bind_rfonts(r, self.font_name)

        self.doc.add_page_break()

    def add_toc(self, title: str = "MỤC LỤC"):
        """Inserts a dynamic Word Table of Contents (auto-updated on PDF export) and page break."""
        p_hdr = self.doc.add_paragraph()
        p_hdr.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_hdr.paragraph_format.space_before = Pt(6)
        p_hdr.paragraph_format.space_after = Pt(12)
        p_hdr.paragraph_format.keep_with_next = True
        r_hdr = p_hdr.add_run(title)
        r_hdr.font.name = self.font_name
        r_hdr.font.size = Pt(16)
        r_hdr.font.bold = True
        r_hdr.font.color.rgb = COLOR_PRIMARY
        _bind_rfonts(r_hdr, self.font_name)

        p_toc = self.doc.add_paragraph()
        p_toc.alignment = WD_ALIGN_PARAGRAPH.LEFT
        r_toc = p_toc.add_run()
        r_toc.font.name = self.font_name
        r_toc.font.size = Pt(13)

        fld_begin = OxmlElement("w:fldChar")
        fld_begin.set(qn("w:fldCharType"), "begin")
        instr = OxmlElement("w:instrText")
        instr.set(qn("xml:space"), "preserve")
        instr.text = 'TOC \\o "1-3" \\h \\z \\u'
        fld_sep = OxmlElement("w:fldChar")
        fld_sep.set(qn("w:fldCharType"), "separate")
        fld_end = OxmlElement("w:fldChar")
        fld_end.set(qn("w:fldCharType"), "end")

        r_toc._r.append(fld_begin)
        r_toc._r.append(instr)
        r_toc._r.append(fld_sep)
        p_toc.add_run("Mục lục tự động (cập nhật khi mở Word hoặc xuất PDF).")
        r_end = p_toc.add_run()
        r_end._r.append(fld_end)

        settings = self.doc.settings.element
        if settings.find(qn("w:updateFields")) is None:
            upd = OxmlElement("w:updateFields")
            upd.set(qn("w:val"), "true")
            settings.append(upd)

        self.doc.add_page_break()

    def _add_styled_heading(
        self,
        style_name: str,
        text: str,
        size_pt: float,
        color: RGBColor,
        sb: int,
        sa: int,
        italic: bool = False,
    ):
        style_arg = style_name if style_name in self.doc.styles else None
        p = self.doc.add_paragraph(style=style_arg)
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(sb)
        p.paragraph_format.space_after = Pt(sa)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(text)
        r.font.name = self.font_name
        r.font.size = Pt(size_pt)
        r.font.bold = True
        r.font.italic = italic
        r.font.color.rgb = color
        _bind_rfonts(r, self.font_name)
        return p

    def add_heading_1(self, text: str):
        return self._add_styled_heading("Heading 1", text, 16.0, COLOR_PRIMARY, 16, 6, italic=False)

    def add_heading_2(self, text: str):
        return self._add_styled_heading("Heading 2", text, 14.0, COLOR_PRIMARY, 12, 6, italic=False)

    def add_heading_3(self, text: str):
        return self._add_styled_heading("Heading 3", text, 14.0, COLOR_PRIMARY, 10, 4, italic=True)

    def add_paragraph(self, text: str, bold_prefix: str = None):
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.3
        p.paragraph_format.space_after = Pt(6)
        if bold_prefix:
            r_bold = p.add_run(bold_prefix + " ")
            r_bold.font.name = self.font_name
            r_bold.font.size = Pt(self.font_size_pt)
            r_bold.font.bold = True
            r_bold.font.color.rgb = COLOR_TEXT
            _bind_rfonts(r_bold, self.font_name)
        r_text = p.add_run(text)
        r_text.font.name = self.font_name
        r_text.font.size = Pt(self.font_size_pt)
        r_text.font.color.rgb = COLOR_TEXT
        _bind_rfonts(r_text, self.font_name)
        return p

    def add_bullet(self, text: str, bold_prefix: str = None):
        p = self.doc.add_paragraph(style="List Bullet")
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.3
        p.paragraph_format.space_after = Pt(4)
        if bold_prefix:
            r_bold = p.add_run(bold_prefix + " ")
            r_bold.font.name = self.font_name
            r_bold.font.size = Pt(self.font_size_pt)
            r_bold.font.bold = True
            r_bold.font.color.rgb = COLOR_TEXT
            _bind_rfonts(r_bold, self.font_name)
        r_text = p.add_run(text)
        r_text.font.name = self.font_name
        r_text.font.size = Pt(self.font_size_pt)
        r_text.font.color.rgb = COLOR_TEXT
        _bind_rfonts(r_text, self.font_name)
        return p

    def add_code_block(self, code: str, caption: str = None):
        """Adds a clean monochrome shaded monospace code block with optional caption above."""
        if caption:
            p_cap = self.doc.add_paragraph()
            p_cap.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p_cap.paragraph_format.space_before = Pt(6)
            p_cap.paragraph_format.space_after = Pt(2)
            p_cap.paragraph_format.keep_with_next = True
            r_cap = p_cap.add_run(caption)
            r_cap.font.name = self.font_name
            r_cap.font.bold = True
            r_cap.font.size = Pt(12)
            r_cap.font.color.rgb = COLOR_SECONDARY
            _bind_rfonts(r_cap, self.font_name)

        tbl = self.doc.add_table(rows=1, cols=1)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        cell = tbl.cell(0, 0)
        cell.width = Cm(16.0)
        set_cell_background(cell, "F7F7F7")
        set_cell_margins(cell, top=100, bottom=100, left=140, right=140)
        _set_cell_borders(cell, color_hex="CCCCCC", sz="4")

        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.15
        r = p.add_run(code.rstrip("\n"))
        r.font.name = "Consolas"
        r.font.size = Pt(10.0)
        r.font.color.rgb = RGBColor(17, 17, 17)
        self.doc.add_paragraph().paragraph_format.space_after = Pt(4)

    def add_callout(self, text: str, title: str = "LƯU Ý"):
        """Creates a restrained monochrome callout block with a dark gray left border."""
        tbl = self.doc.add_table(rows=1, cols=1)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        cell = tbl.cell(0, 0)
        cell.width = Cm(16.0)
        set_cell_background(cell, "F5F5F5")
        set_cell_margins(cell, top=120, bottom=120, left=200, right=160)

        tc_pr = cell._tc.get_or_add_tcPr()
        borders = parse_xml(f'''
            <w:tcBorders {nsdecls("w")}>
                <w:top w:val="none"/>
                <w:left w:val="single" w:sz="18" w:space="0" w:color="4B5563"/>
                <w:bottom w:val="none"/>
                <w:right w:val="none"/>
            </w:tcBorders>
        ''')
        tc_pr.append(borders)

        p_title = cell.paragraphs[0]
        p_title.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p_title.paragraph_format.space_after = Pt(3)
        r_title = p_title.add_run(title)
        r_title.font.name = self.font_name
        r_title.font.bold = True
        r_title.font.size = Pt(13)
        r_title.font.color.rgb = COLOR_ACCENT
        _bind_rfonts(r_title, self.font_name)

        p_body = cell.add_paragraph()
        p_body.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p_body.paragraph_format.line_spacing = 1.25
        p_body.paragraph_format.space_after = Pt(0)
        r_text = p_body.add_run(text)
        r_text.font.name = self.font_name
        r_text.font.size = Pt(13)
        r_text.font.color.rgb = COLOR_TEXT
        _bind_rfonts(r_text, self.font_name)
        self.doc.add_paragraph().paragraph_format.space_after = Pt(4)

    def add_table(self, headers: list[str], rows: list[list[str]], col_widths: list[float] = None, caption: str = None):
        """Adds a formal print-friendly grid table (light gray header, black text, crisp borders)."""
        ncols = len(headers)
        if ncols == 0:
            return

        if caption:
            cap_text = caption.strip()
            if not re.match(r"^(?:Bảng|Table)\b", cap_text, re.IGNORECASE):
                cap_text = f"Bảng: {cap_text}"
            p_cap = self.doc.add_paragraph()
            p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_cap.paragraph_format.space_before = Pt(8)
            p_cap.paragraph_format.space_after = Pt(3)
            p_cap.paragraph_format.keep_with_next = True
            r_cap = p_cap.add_run(cap_text)
            r_cap.font.name = self.font_name
            r_cap.font.bold = True
            r_cap.font.size = Pt(13)
            r_cap.font.color.rgb = COLOR_PRIMARY
            _bind_rfonts(r_cap, self.font_name)

        tbl = self.doc.add_table(rows=len(rows) + 1, cols=ncols)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER

        hdr_row = tbl.rows[0]
        for col_idx, text in enumerate(headers):
            cell = hdr_row.cells[col_idx]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_background(cell, "EAEAEA")
            set_cell_margins(cell, top=110, bottom=110, left=130, right=130)
            _set_cell_borders(cell, color_hex="808080", sz="4")
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.line_spacing = 1.15
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(str(text))
            r.font.name = self.font_name
            r.font.bold = True
            r.font.color.rgb = COLOR_PRIMARY
            r.font.size = Pt(12.5)
            _bind_rfonts(r, self.font_name)

        for row_idx, row_data in enumerate(rows):
            row = tbl.rows[row_idx + 1]
            for col_idx in range(ncols):
                text = row_data[col_idx] if col_idx < len(row_data) else ""
                cell = row.cells[col_idx]
                cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
                set_cell_background(cell, "FFFFFF")
                set_cell_margins(cell, top=90, bottom=90, left=130, right=130)
                _set_cell_borders(cell, color_hex="808080", sz="4")
                p = cell.paragraphs[0]
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.line_spacing = 1.15
                p.paragraph_format.space_after = Pt(0)
                r = p.add_run(str(text))
                r.font.name = self.font_name
                r.font.color.rgb = COLOR_TEXT
                r.font.size = Pt(12.0)
                _bind_rfonts(r, self.font_name)

        if col_widths:
            for row in tbl.rows:
                for col_idx, width in enumerate(col_widths[:ncols]):
                    row.cells[col_idx].width = Inches(width)

        self.doc.add_paragraph().paragraph_format.space_after = Pt(6)

    def add_image(self, image_path: str, width_inches: float = 5.8, caption: str = None):
        """Embeds an image centered with optional caption (avoids doubling 'Hình: Hình')."""
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Image not found: {image_path}")
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(2)
        if caption:
            p.paragraph_format.keep_with_next = True
        run = p.add_run()
        run.add_picture(image_path, width=Inches(width_inches))

        if caption:
            cap_text = caption.strip()
            if not re.match(r"^(?:Hình|Figure|Fig\.|Sơ đồ|Bảng|Table)\b", cap_text, re.IGNORECASE):
                cap_text = f"Hình: {cap_text}"
            p_cap = self.doc.add_paragraph()
            p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_cap.paragraph_format.space_after = Pt(8)
            r_cap = p_cap.add_run(cap_text)
            r_cap.font.name = self.font_name
            r_cap.font.italic = True
            r_cap.font.size = Pt(13)
            r_cap.font.color.rgb = COLOR_SECONDARY
            _bind_rfonts(r_cap, self.font_name)

    def add_references(self, items: list[str], title: str = "TÀI LIỆU THAM KHẢO"):
        """Adds a numbered references section with hanging indentation."""
        if not items:
            return
        self.add_heading_1(title)
        for idx, ref in enumerate(items, start=1):
            clean_ref = ref.strip()
            prefix = "" if re.match(r"^\[\d+\]", clean_ref) else f"[{idx}] "
            p = self.doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.line_spacing = 1.25
            p.paragraph_format.left_indent = Inches(0.35)
            p.paragraph_format.first_line_indent = Inches(-0.35)
            p.paragraph_format.space_after = Pt(4)
            r = p.add_run(f"{prefix}{clean_ref}")
            r.font.name = self.font_name
            r.font.size = Pt(13)
            r.font.color.rgb = COLOR_TEXT
            _bind_rfonts(r, self.font_name)

    def save(self, filepath: str):
        """Saves the document to disk."""
        os.makedirs(os.path.dirname(os.path.abspath(filepath)), exist_ok=True)
        self.doc.save(filepath)
