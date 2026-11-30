#!/usr/bin/env python3
"""Ghép nhiều file Markdown của dự án thành một file .docx.

Cách chạy (dùng venv có python-docx + markdown-it-py):
    ~/tools/docvenv/bin/python tools/md2docx.py OUT.docx "Tiêu đề" "Phụ đề" file1.md file2.md ...

Hỗ trợ đúng tập Markdown mà tài liệu dự án dùng: heading, đoạn văn, đậm/nghiêng/code, link (chỉ giữ chữ),
danh sách lồng nhau (gạch đầu dòng + đánh số), bảng, khối code, trích dẫn (>), <details>.
Mỗi file bắt đầu ở trang mới. Có mục lục (Word: bấm "Update fields"; LibreOffice: Tools > Update > Update All).
"""
import datetime
import os
import re
import sys

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_BREAK, WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from docx.image.image import Image as DocxImage
from markdown_it import MarkdownIt

BODY_FONT = "Arial"
MONO_FONT = "Courier New"
ACCENT = RGBColor(0x1F, 0x4E, 0x79)


# ---------------------------------------------------------------- tiện ích XML
def shade(element_pr, fill):
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    element_pr.append(shd)


def para_border_left(p, color="1F4E79", size=18):
    pPr = p._p.get_or_add_pPr()
    bdr = OxmlElement("w:pBdr")
    left = OxmlElement("w:left")
    left.set(qn("w:val"), "single")
    left.set(qn("w:sz"), str(size))
    left.set(qn("w:space"), "8")
    left.set(qn("w:color"), color)
    bdr.append(left)
    pPr.append(bdr)


def set_font(style, name, size=None, bold=None, color=None):
    style.font.name = name
    rpr = style.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    for attr in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme"):
        if rfonts.get(qn(attr)) is not None:
            del rfonts.attrib[qn(attr)]
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(attr), name)
    if size:
        style.font.size = Pt(size)
    if bold is not None:
        style.font.bold = bold
    if color is not None:
        style.font.color.rgb = color


def add_field(paragraph, instr, placeholder=""):
    """Chèn một field Word (PAGE, NUMPAGES...) vào đoạn."""
    run = paragraph.add_run()
    b = OxmlElement("w:fldChar"); b.set(qn("w:fldCharType"), "begin")
    t = OxmlElement("w:instrText"); t.set(qn("xml:space"), "preserve"); t.text = instr
    s = OxmlElement("w:fldChar"); s.set(qn("w:fldCharType"), "separate")
    run._r.append(b); run._r.append(t); run._r.append(s)
    r2 = paragraph.add_run(placeholder)
    e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), "end")
    r2._r.append(e)


# ---------------------------------------------------------------- bộ chuyển đổi
class Converter:
    def __init__(self):
        self.doc = Document()
        self.md = MarkdownIt("commonmark").enable("table")
        self.headings = []          # (level, text) để dựng mục lục tĩnh
        self._setup_styles()

    # ---- kiểu chữ, khổ giấy
    def _setup_styles(self):
        sec = self.doc.sections[0]
        sec.page_height, sec.page_width = Cm(29.7), Cm(21.0)
        sec.left_margin = sec.right_margin = Cm(2.0)
        sec.top_margin = sec.bottom_margin = Cm(2.0)
        st = self.doc.styles
        set_font(st["Normal"], BODY_FONT, 10.5)
        st["Normal"].paragraph_format.space_after = Pt(4)
        st["Normal"].paragraph_format.line_spacing = 1.15
        sizes = {1: 18, 2: 14, 3: 12, 4: 11}
        for lvl, sz in sizes.items():
            h = st[f"Heading {lvl}"]
            set_font(h, BODY_FONT, sz, True, ACCENT)
            h.paragraph_format.space_before = Pt(14 if lvl <= 2 else 10)
            h.paragraph_format.space_after = Pt(6)
            h.paragraph_format.keep_with_next = True
        set_font(st["Title"], BODY_FONT, 26, True, ACCENT)
        for name in ("List Bullet", "List Bullet 2", "List Bullet 3"):
            set_font(st[name], BODY_FONT, 10.5)
            st[name].paragraph_format.space_after = Pt(2)

    # ---- phần chữ trong dòng
    def _inline(self, paragraph, children, base_size=None, force_bold=False):
        bold = italic = False
        for tok in children or []:
            t = tok.type
            if t == "strong_open": bold = True; continue
            if t == "strong_close": bold = False; continue
            if t == "em_open": italic = True; continue
            if t == "em_close": italic = False; continue
            if t in ("link_open", "link_close"): continue
            if t in ("softbreak",): paragraph.add_run(" "); continue
            if t == "hardbreak": paragraph.add_run().add_break(); continue
            if t == "image":
                self._image(paragraph, tok)
                continue
            if t == "html_inline":
                if tok.content.lower().startswith("<br"):
                    paragraph.add_run().add_break()
                continue
            text = tok.content
            if not text: continue
            run = paragraph.add_run(text)
            run.bold = bold or force_bold or None
            run.italic = italic or None
            if base_size: run.font.size = Pt(base_size)
            if t == "code_inline":
                run.font.name = MONO_FONT
                run._r.get_or_add_rPr().find(qn("w:rFonts")).set(qn("w:hAnsi"), MONO_FONT)
                run.font.color.rgb = RGBColor(0x9C, 0x27, 0x06)
                if base_size: run.font.size = Pt(base_size - 0.5)

    # ---- hình (draw.io xuất PNG)
    def _image(self, paragraph, tok):
        src = os.path.normpath(os.path.join(self.base_dir, tok.attrs.get("src", "")))
        if not os.path.exists(src):
            paragraph.add_run(f"[THIẾU HÌNH: {src}]").bold = True
            return
        img = DocxImage.from_file(src)
        dpi = 192.0  # PNG xuất với -s 2 (gấp đôi 96 dpi)
        w_cm = img.px_width / dpi * 2.54
        h_cm = img.px_height / dpi * 2.54
        scale = min(1.0, 17.0 / w_cm, 21.0 / h_cm)
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        paragraph.paragraph_format.keep_with_next = True
        paragraph.add_run().add_picture(src, width=Cm(w_cm * scale))
        alt = "".join(c.content for c in (tok.children or []))
        if alt:
            self._pending_caption = alt

    # ---- khối code
    def _code(self, text, indent_cm=0.0):
        lines = text.rstrip("\n").split("\n")
        # co chữ để dòng dài nhất vừa khổ giấy (Courier: 1 ký tự ≈ 0.6 × cỡ chữ)
        usable_pt = (17.0 - indent_cm - 0.4) / 2.54 * 72
        longest = max(len(l) for l in lines) or 1
        size = max(6.0, min(8.5, usable_pt / (0.6 * longest)))
        for i, line in enumerate(lines):
            p = self.doc.add_paragraph()
            pf = p.paragraph_format
            pf.space_after = Pt(0); pf.space_before = Pt(4 if i == 0 else 0)
            pf.line_spacing = 1.0
            pf.left_indent = Cm(indent_cm + 0.3)
            pf.keep_with_next = i < len(lines) - 1 and len(lines) <= 25
            shade(p._p.get_or_add_pPr(), "F2F2F2")
            r = p.add_run(line if line else " ")
            r.font.name = MONO_FONT; r.font.size = Pt(size)
            r._r.get_or_add_rPr().find(qn("w:rFonts")).set(qn("w:hAnsi"), MONO_FONT)
        self.doc.add_paragraph().paragraph_format.space_after = Pt(2)

    # ---- bảng
    def _table(self, tokens, i):
        rows, row, cell = [], None, None
        header_rows = 0
        in_head = False
        while tokens[i].type != "table_close":
            t = tokens[i]
            if t.type == "thead_open": in_head = True
            elif t.type == "thead_close": in_head = False
            elif t.type == "tr_open": row = []
            elif t.type == "tr_close":
                rows.append(row)
                if in_head: header_rows += 1
            elif t.type == "inline": row.append(t)
            i += 1
        ncol = max(len(r) for r in rows)
        lens = [0] * ncol
        for r in rows:
            for ci, tok in enumerate(r):
                lens[ci] = max(lens[ci], min(len(tok.content), 60))
        total_cm = 17.0
        raw = [max(l, 6) for l in lens]
        widths = [max(1.4, total_cm * l / sum(raw)) for l in raw]
        k = total_cm / sum(widths)
        widths = [w * k for w in widths]
        table = self.doc.add_table(rows=len(rows), cols=ncol)
        table.autofit = False
        for ci, col in enumerate(table.columns):
            col.width = Cm(widths[ci])
        for gc, w in zip(table._tbl.tblGrid.findall(qn("w:gridCol")), widths):
            gc.set(qn("w:w"), str(int(Cm(w).twips)))
        table.style = "Table Grid"
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        size = 9 if ncol <= 4 else 8.5
        for ri, r in enumerate(rows):
            for ci in range(ncol):
                c = table.cell(ri, ci)
                c.width = Cm(widths[ci])
                p = c.paragraphs[0]
                p.paragraph_format.space_after = Pt(1)
                p.paragraph_format.line_spacing = 1.0
                if ci < len(r):
                    self._inline(p, r[ci].children, base_size=size, force_bold=ri < header_rows)
                if ri < header_rows:
                    shade(c._tc.get_or_add_tcPr(), "D9E2F3")
        # lặp lại hàng tiêu đề khi bảng sang trang
        for ri in range(header_rows):
            trPr = table.rows[ri]._tr.get_or_add_trPr()
            th = OxmlElement("w:tblHeader"); th.set(qn("w:val"), "true"); trPr.append(th)
        self.doc.add_paragraph().paragraph_format.space_after = Pt(2)
        return i

    # ---- một file markdown
    def add_markdown(self, text, first=False, base_dir="."):
        self.base_dir = base_dir
        text = re.sub(r"<details>\s*<summary>(.*?)</summary>", r"**▸ \1:**", text, flags=re.S)
        text = text.replace("</details>", "")
        tokens = self.md.parse(text)
        if not first:
            self.doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
        list_stack = []      # mỗi phần tử: {"type": "ul"/"ol", "n": số kế tiếp}
        item_first_para = []
        quote = 0
        i = 0
        while i < len(tokens):
            t = tokens[i]
            ty = t.type
            if ty == "heading_open":
                lvl = int(t.tag[1])
                inline = tokens[i + 1]
                h = self.doc.add_heading(level=min(lvl, 4))
                self._inline(h, inline.children)
                self.headings.append((lvl, inline.content))
                i += 3; continue
            if ty == "bullet_list_open":
                list_stack.append({"type": "ul", "n": 0})
            elif ty == "ordered_list_open":
                start = int(t.attrs.get("start", 1)) if t.attrs else 1
                list_stack.append({"type": "ol", "n": start})
            elif ty in ("bullet_list_close", "ordered_list_close"):
                list_stack.pop()
                if not list_stack:
                    self.doc.add_paragraph().paragraph_format.space_after = Pt(0)
            elif ty == "list_item_open":
                item_first_para.append(True)
            elif ty == "list_item_close":
                item_first_para.pop()
                if list_stack and list_stack[-1]["type"] == "ol":
                    list_stack[-1]["n"] += 1
            elif ty == "blockquote_open":
                quote += 1
            elif ty == "blockquote_close":
                quote -= 1
            elif ty == "paragraph_open":
                inline = tokens[i + 1]
                depth = len(list_stack)
                if depth and item_first_para and item_first_para[-1]:
                    top = list_stack[-1]
                    if top["type"] == "ul":
                        p = self.doc.add_paragraph(style=["List Bullet", "List Bullet 2", "List Bullet 3"][min(depth, 3) - 1])
                    else:
                        p = self.doc.add_paragraph()
                        p.paragraph_format.left_indent = Cm(0.75 * depth)
                        p.paragraph_format.first_line_indent = Cm(-0.6)
                        p.paragraph_format.space_after = Pt(2)
                        p.add_run(f"{top['n']}.  ")
                    item_first_para[-1] = False
                elif depth:
                    p = self.doc.add_paragraph()
                    p.paragraph_format.left_indent = Cm(0.75 * depth)
                    p.paragraph_format.space_after = Pt(2)
                else:
                    p = self.doc.add_paragraph()
                if quote:
                    p.paragraph_format.left_indent = Cm(0.5)
                    p.paragraph_format.space_after = Pt(2)
                    shade(p._p.get_or_add_pPr(), "EEF3FA")
                    para_border_left(p)
                self._inline(p, inline.children)
                if getattr(self, "_pending_caption", None):
                    cap = self.doc.add_paragraph()
                    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    r = cap.add_run(self._pending_caption); r.italic = True; r.font.size = Pt(9)
                    self._pending_caption = None
                i += 3; continue
            elif ty in ("fence", "code_block"):
                self._code(t.content, indent_cm=0.75 * len(list_stack))
            elif ty == "table_open":
                i = self._table(tokens, i)
            elif ty == "hr":
                p = self.doc.add_paragraph()
            i += 1

    # ---- trang bìa + mục lục
    def cover(self, title, subtitle):
        p = self.doc.add_paragraph(style="Title")
        p.paragraph_format.space_before = Pt(160)
        p.add_run(title)
        p2 = self.doc.add_paragraph()
        r = p2.add_run(subtitle); r.font.size = Pt(14); r.font.color.rgb = ACCENT
        p3 = self.doc.add_paragraph()
        p3.add_run(f"Cập nhật: {datetime.date.today():%d/%m/%Y}").font.size = Pt(11)
        p4 = self.doc.add_paragraph()
        p4.paragraph_format.space_before = Pt(200)
        r = p4.add_run("Mục lục ở trang sau. Trong Word: chuột phải vào mục lục → Update Field để có số trang. "
                       "Trong LibreOffice: Tools → Update → Update All.")
        r.italic = True; r.font.size = Pt(9)
        self.doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
        h = self.doc.add_paragraph()
        r = h.add_run("Mục lục"); r.bold = True; r.font.size = Pt(18); r.font.color.rgb = ACCENT
        self._toc_par = self.doc.add_paragraph()

    def finish_toc(self):
        """Field TOC; phần hiển thị sẵn = danh sách heading cấp 1–2 (chưa có số trang)."""
        p = self._toc_par
        run = p.add_run()
        b = OxmlElement("w:fldChar"); b.set(qn("w:fldCharType"), "begin"); b.set(qn("w:dirty"), "true")
        t = OxmlElement("w:instrText"); t.set(qn("xml:space"), "preserve"); t.text = 'TOC \\o "1-1" \\h \\z \\u'
        s = OxmlElement("w:fldChar"); s.set(qn("w:fldCharType"), "separate")
        run._r.append(b); run._r.append(t); run._r.append(s)
        last = p
        for lvl, text in self.headings:
            if lvl > 1: continue
            np_ = OxmlElement("w:p")
            last._p.addnext(np_)
            from docx.text.paragraph import Paragraph
            para = Paragraph(np_, p._parent)
            para.paragraph_format.left_indent = Cm(0 if lvl == 1 else 0.8)
            para.paragraph_format.space_after = Pt(1 if lvl == 2 else 3)
            rr = para.add_run(re.sub(r"[*`]", "", text))
            rr.bold = lvl == 1
            rr.font.size = Pt(10.5 if lvl == 1 else 9.5)
            last = para
        end_run = last.add_run()
        e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), "end")
        end_run._r.append(e)
        # nhắc Word cập nhật field khi mở
        settings = self.doc.settings.element
        uf = OxmlElement("w:updateFields"); uf.set(qn("w:val"), "true")
        settings.append(uf)

    def footer(self, text):
        for sec in self.doc.sections:
            fp = sec.footer.paragraphs[0]
            fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = fp.add_run(text + "  ·  Trang "); r.font.size = Pt(8)
            add_field(fp, "PAGE", "1")
            for r in fp.runs: r.font.size = Pt(8)


def main():
    out, title, subtitle, *files = sys.argv[1:]
    c = Converter()
    c.cover(title, subtitle)
    for n, f in enumerate(files):
        with open(f, encoding="utf-8") as fh:
            c.add_markdown(fh.read(), first=False, base_dir=os.path.dirname(os.path.abspath(f)))
    c.finish_toc()
    c.footer(title)
    c.doc.save(out)
    print("wrote", out, "headings:", len(c.headings))


if __name__ == "__main__":
    main()
