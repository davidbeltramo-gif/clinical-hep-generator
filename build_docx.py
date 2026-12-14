"""Build an ultra-minimal, editable Microsoft Word (.docx) Home Exercise Program handout."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor

ROOT_DIR = Path(r"C:\Users\david\.gemini\antigravity\scratch\patient-hep")
DATA_PATH = ROOT_DIR / "program_data.json"
ASSETS_DIR = ROOT_DIR / "assets"
OUT_DIR = ROOT_DIR / "out"
OUT_DOCX = OUT_DIR / "Patient_Home_Exercise_Program_Editable.docx"

# Monochrome + ONE red signal palette (Nothing x Instrument restraint)
HEX_BLACK = "000000"
HEX_BODY = "222222"
HEX_PROG = "444444"
HEX_MUTED = "5E5E5E"
HEX_SUBTLE = "888888"
HEX_RULE = "DCDCD8"
HEX_WHITE = "FFFFFF"
HEX_RED = "D71921"

RGB_BLACK = RGBColor(0x00, 0x00, 0x00)
RGB_BODY = RGBColor(0x22, 0x22, 0x22)
RGB_PROG = RGBColor(0x44, 0x44, 0x44)
RGB_MUTED = RGBColor(0x5E, 0x5E, 0x5E)
RGB_SUBTLE = RGBColor(0x88, 0x88, 0x88)
RGB_RED = RGBColor(0xD7, 0x19, 0x21)

FONT_SANS = "Segoe UI"
FONT_MONO = "Consolas"

PAGE_WIDTH_IN = 8.5
PAGE_HEIGHT_IN = 11.0
MARGIN_TB_IN = 0.45
MARGIN_LR_IN = 0.50
CONTENT_WIDTH_IN = PAGE_WIDTH_IN - 2 * MARGIN_LR_IN  # 7.50 in
DXA_PER_INCH = 1440


def inches_to_dxa(inches: float) -> int:
    return int(round(inches * DXA_PER_INCH))


def pt_to_eighths(pts: float) -> int:
    return int(round(pts * 8))


def set_run_font(
    run,
    font_name: str = FONT_SANS,
    size_pt: float = 9.0,
    color: RGBColor = RGB_BODY,
    bold: bool = False,
    italic: bool = False,
    letter_spacing_pt: float | None = None,
) -> None:
    run.font.name = font_name
    run.font.size = Pt(size_pt)
    run.font.color.rgb = color
    run.bold = bold
    run.italic = italic

    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    rFonts.set(qn("w:ascii"), font_name)
    rFonts.set(qn("w:hAnsi"), font_name)
    rFonts.set(qn("w:cs"), font_name)

    if letter_spacing_pt is not None:
        spacing = rPr.find(qn("w:spacing"))
        if spacing is None:
            spacing = OxmlElement("w:spacing")
            rPr.append(spacing)
        spacing.set(qn("w:val"), str(int(round(letter_spacing_pt * 20))))


def set_paragraph_spacing(
    p,
    before_pt: float = 0.0,
    after_pt: float = 0.0,
    line_spacing: float | None = None,
    align: WD_ALIGN_PARAGRAPH | None = None,
    keep_with_next: bool = False,
    keep_together: bool = False,
) -> None:
    pf = p.paragraph_format
    pf.space_before = Pt(before_pt)
    pf.space_after = Pt(after_pt)
    if line_spacing is not None:
        pf.line_spacing = line_spacing
    if align is not None:
        p.alignment = align
    pf.keep_with_next = keep_with_next
    pf.keep_together = keep_together


def set_table_fixed_widths(table, col_widths_in: Iterable[float]) -> None:
    widths = list(col_widths_in)
    total_dxa = sum(inches_to_dxa(w) for w in widths)

    tblPr = table._tbl.tblPr
    tblW = tblPr.find(qn("w:tblW"))
    if tblW is None:
        tblW = OxmlElement("w:tblW")
        tblPr.append(tblW)
    tblW.set(qn("w:w"), str(total_dxa))
    tblW.set(qn("w:type"), "dxa")

    tblLayout = tblPr.find(qn("w:tblLayout"))
    if tblLayout is None:
        tblLayout = OxmlElement("w:tblLayout")
        tblPr.append(tblLayout)
    tblLayout.set(qn("w:type"), "fixed")

    tblInd = tblPr.find(qn("w:tblInd"))
    if tblInd is None:
        tblInd = OxmlElement("w:tblInd")
        tblPr.append(tblInd)
    tblInd.set(qn("w:w"), "0")
    tblInd.set(qn("w:type"), "dxa")

    tblGrid = table._tbl.tblGrid
    for existing in list(tblGrid):
        tblGrid.remove(existing)
    for w in widths:
        gridCol = OxmlElement("w:gridCol")
        gridCol.set(qn("w:w"), str(inches_to_dxa(w)))
        tblGrid.append(gridCol)

    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False


def set_cell_width(cell, width_in: float) -> None:
    dxa = inches_to_dxa(width_in)
    tcPr = cell._tc.get_or_add_tcPr()
    tcW = tcPr.find(qn("w:tcW"))
    if tcW is None:
        tcW = OxmlElement("w:tcW")
        tcPr.append(tcW)
    tcW.set(qn("w:w"), str(dxa))
    tcW.set(qn("w:type"), "dxa")


def set_cell_shading(cell, fill_hex: str) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    existing = tcPr.find(qn("w:shd"))
    if existing is not None:
        tcPr.remove(existing)
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="{fill_hex}"/>')
    tcPr.append(shd)


def set_cell_margins(
    cell, top_pt: float = 4, bottom_pt: float = 4, left_pt: float = 6, right_pt: float = 6
) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    existing = tcPr.find(qn("w:tcMar"))
    if existing is not None:
        tcPr.remove(existing)
    tcMar = OxmlElement("w:tcMar")
    for side, val_pt in (("top", top_pt), ("bottom", bottom_pt), ("left", left_pt), ("right", right_pt)):
        el = OxmlElement(f"w:{side}")
        el.set(qn("w:w"), str(int(round(val_pt * 20))))
        el.set(qn("w:type"), "dxa")
        tcMar.append(el)
    tcPr.append(tcMar)


def set_cell_borders(
    cell,
    top: tuple[str, float] | None = None,
    bottom: tuple[str, float] | None = None,
    left: tuple[str, float] | None = None,
    right: tuple[str, float] | None = None,
) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    existing = tcPr.find(qn("w:tcBorders"))
    if existing is not None:
        tcPr.remove(existing)
    tcBorders = OxmlElement("w:tcBorders")
    for side, spec in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        el = OxmlElement(f"w:{side}")
        if spec is None:
            el.set(qn("w:val"), "none")
        else:
            color_hex, size_pt = spec
            el.set(qn("w:val"), "single")
            el.set(qn("w:sz"), str(pt_to_eighths(size_pt)))
            el.set(qn("w:space"), "0")
            el.set(qn("w:color"), color_hex)
        tcBorders.append(el)
    tcPr.append(tcBorders)


def set_table_borders(
    table,
    outer_hex: str | None = None,
    outer_pt: float = 0.5,
    inner_hex: str | None = None,
    inner_pt: float = 0.5,
) -> None:
    tblPr = table._tbl.tblPr
    existing = tblPr.find(qn("w:tblBorders"))
    if existing is not None:
        tblPr.remove(existing)
    tblBorders = OxmlElement("w:tblBorders")
    for side in ("top", "bottom", "left", "right"):
        el = OxmlElement(f"w:{side}")
        if outer_hex is None:
            el.set(qn("w:val"), "none")
        else:
            el.set(qn("w:val"), "single")
            el.set(qn("w:sz"), str(pt_to_eighths(outer_pt)))
            el.set(qn("w:space"), "0")
            el.set(qn("w:color"), outer_hex)
        tblBorders.append(el)
    for side in ("insideH", "insideV"):
        el = OxmlElement(f"w:{side}")
        if inner_hex is None:
            el.set(qn("w:val"), "none")
        else:
            el.set(qn("w:val"), "single")
            el.set(qn("w:sz"), str(pt_to_eighths(inner_pt)))
            el.set(qn("w:space"), "0")
            el.set(qn("w:color"), inner_hex)
        tblBorders.append(el)
    tblPr.append(tblBorders)


def set_row_cant_split(row) -> None:
    trPr = row._tr.get_or_add_trPr()
    if trPr.find(qn("w:cantSplit")) is None:
        trPr.append(OxmlElement("w:cantSplit"))


def set_row_min_height(row, height_in: float) -> None:
    trPr = row._tr.get_or_add_trPr()
    existing = trPr.find(qn("w:trHeight"))
    if existing is not None:
        trPr.remove(existing)
    trHeight = OxmlElement("w:trHeight")
    trHeight.set(qn("w:val"), str(inches_to_dxa(height_in)))
    trHeight.set(qn("w:hRule"), "atLeast")
    trPr.append(trHeight)


def add_field(p, field_name: str, placeholder: str = "1") -> None:
    """Insert an OOXML dynamic field (e.g., PAGE or NUMPAGES) with consistent styling."""
    for kind in ("begin", "instr", "separate", "text", "end"):
        run = p.add_run()
        set_run_font(run, FONT_MONO, 7.5, RGB_MUTED)
        if kind == "begin":
            fldChar = OxmlElement("w:fldChar")
            fldChar.set(qn("w:fldCharType"), "begin")
            run._r.append(fldChar)
        elif kind == "instr":
            instr = OxmlElement("w:instrText")
            instr.set(qn("xml:space"), "preserve")
            instr.text = f" {field_name} "
            run._r.append(instr)
        elif kind == "separate":
            fldChar = OxmlElement("w:fldChar")
            fldChar.set(qn("w:fldCharType"), "separate")
            run._r.append(fldChar)
        elif kind == "text":
            run.text = placeholder
        elif kind == "end":
            fldChar = OxmlElement("w:fldChar")
            fldChar.set(qn("w:fldCharType"), "end")
            run._r.append(fldChar)


def add_spacer(doc: Document, height_pt: float = 6.0) -> None:
    p = doc.add_paragraph()
    set_paragraph_spacing(p, before_pt=0, after_pt=0, line_spacing=Pt(height_pt))
    p.paragraph_format.line_spacing = Pt(height_pt)
    r = p.add_run()
    set_run_font(r, FONT_SANS, max(1.0, min(height_pt, 6.0)), RGB_BODY)


def configure_footer(doc: Document, data: dict) -> None:
    section = doc.sections[0]
    section.different_first_page_header_footer = False

    # Keep header empty and compact
    hp0 = section.header.paragraphs[0]
    set_paragraph_spacing(hp0, before_pt=0, after_pt=0, line_spacing=Pt(1))

    # Running Footer on all pages
    footer = section.footer
    fp0 = footer.paragraphs[0]
    fp0._element.getparent().remove(fp0._element)

    ftbl = footer.add_table(rows=1, cols=2, width=Inches(CONTENT_WIDTH_IN))
    set_table_fixed_widths(ftbl, [6.25, 1.25])
    set_table_borders(ftbl, outer_hex=None, inner_hex=None)
    set_row_cant_split(ftbl.rows[0])

    f_left, f_right = ftbl.rows[0].cells
    set_cell_width(f_left, 6.25)
    set_cell_width(f_right, 1.25)
    set_cell_margins(f_left, top_pt=3, bottom_pt=0, left_pt=0, right_pt=4)
    set_cell_margins(f_right, top_pt=3, bottom_pt=0, left_pt=4, right_pt=0)
    set_cell_borders(f_left, top=(HEX_RULE, 0.5))
    set_cell_borders(f_right, top=(HEX_RULE, 0.5))

    p_fl = f_left.paragraphs[0]
    set_paragraph_spacing(p_fl, before_pt=0, after_pt=0)
    r_fl = p_fl.add_run(data["safetyLine"])
    set_run_font(r_fl, FONT_SANS, 7.5, RGB_MUTED)

    p_fr = f_right.paragraphs[0]
    set_paragraph_spacing(p_fr, before_pt=0, after_pt=0, align=WD_ALIGN_PARAGRAPH.RIGHT)
    r_p1 = p_fr.add_run("Page ")
    set_run_font(r_p1, FONT_MONO, 7.5, RGB_MUTED)
    add_field(p_fr, "PAGE", "1")
    r_p2 = p_fr.add_run(" of ")
    set_run_font(r_p2, FONT_MONO, 7.5, RGB_MUTED)
    add_field(p_fr, "NUMPAGES", "4")


def build_masthead(doc: Document, data: dict) -> None:
    tbl = doc.add_table(rows=1, cols=2)
    set_table_fixed_widths(tbl, [5.1, 2.4])
    set_table_borders(tbl, outer_hex=None, inner_hex=None)
    set_row_cant_split(tbl.rows[0])

    c_left, c_right = tbl.rows[0].cells
    set_cell_width(c_left, 5.1)
    set_cell_width(c_right, 2.4)
    c_left.vertical_alignment = WD_ALIGN_VERTICAL.BOTTOM
    c_right.vertical_alignment = WD_ALIGN_VERTICAL.BOTTOM
    set_cell_margins(c_left, top_pt=0, bottom_pt=6, left_pt=0, right_pt=6)
    set_cell_margins(c_right, top_pt=0, bottom_pt=6, left_pt=6, right_pt=0)
    set_cell_borders(c_left, bottom=(HEX_BLACK, 1.5))
    set_cell_borders(c_right, bottom=(HEX_BLACK, 1.5))

    p_title = c_left.paragraphs[0]
    set_paragraph_spacing(p_title, before_pt=0, after_pt=1.5, line_spacing=1.0)
    r_title = p_title.add_run(data["programTitle"])
    set_run_font(r_title, FONT_SANS, 18.0, RGB_BLACK, bold=True)

    p_sub = c_left.add_paragraph()
    set_paragraph_spacing(p_sub, before_pt=0, after_pt=0, line_spacing=1.0)
    r_sub = p_sub.add_run(data["programSubtitle"].upper())
    set_run_font(r_sub, FONT_MONO, 8.0, RGB_MUTED, letter_spacing_pt=0.9)

    p_meta = c_right.paragraphs[0]
    set_paragraph_spacing(p_meta, before_pt=0, after_pt=0, align=WD_ALIGN_PARAGRAPH.RIGHT)
    r_meta = p_meta.add_run(f"{data['programCode']}  |  {len(data['exercises'])} EXERCISES")
    set_run_font(r_meta, FONT_MONO, 8.0, RGB_MUTED, letter_spacing_pt=0.8)


def build_patient_strip(doc: Document, data: dict) -> None:
    pf = data["patientFields"]
    cols = [
        ("PATIENT", pf.get("patientName", "") or " ", 2.50),
        ("DATE", pf.get("date", "") or " ", 1.35),
        ("CLINICIAN", pf.get("clinician", "") or " ", 2.25),
        ("FREQUENCY", pf.get("frequency", "") or " ", 1.40),
    ]
    widths = [c[2] for c in cols]

    tbl = doc.add_table(rows=1, cols=4)
    set_table_fixed_widths(tbl, widths)
    set_table_borders(tbl, outer_hex=None, inner_hex=None)
    set_row_cant_split(tbl.rows[0])

    for idx, (label, value, width_in) in enumerate(cols):
        cell = tbl.rows[0].cells[idx]
        set_cell_width(cell, width_in)
        set_cell_shading(cell, HEX_WHITE)
        set_cell_margins(
            cell,
            top_pt=5,
            bottom_pt=5,
            left_pt=0 if idx == 0 else 6,
            right_pt=0 if idx == 3 else 6,
        )
        set_cell_borders(cell, bottom=(HEX_RULE, 0.5))

        p_lbl = cell.paragraphs[0]
        set_paragraph_spacing(p_lbl, before_pt=0, after_pt=1.5, line_spacing=1.0)
        r_lbl = p_lbl.add_run(label)
        set_run_font(r_lbl, FONT_MONO, 7.2, RGB_MUTED, bold=True, letter_spacing_pt=0.9)

        p_val = cell.add_paragraph()
        set_paragraph_spacing(p_val, before_pt=0, after_pt=0, line_spacing=1.05)
        r_val = p_val.add_run(value)
        set_run_font(r_val, FONT_SANS, 9.0, RGB_BLACK)


def build_precaution_strip(doc: Document, data: dict) -> None:
    prec = data["precaution"]
    tbl = doc.add_table(rows=1, cols=1)
    set_table_fixed_widths(tbl, [CONTENT_WIDTH_IN])
    set_table_borders(tbl, outer_hex=None, inner_hex=None)
    set_row_cant_split(tbl.rows[0])

    cell = tbl.rows[0].cells[0]
    set_cell_width(cell, CONTENT_WIDTH_IN)
    set_cell_shading(cell, HEX_WHITE)
    set_cell_margins(cell, top_pt=2.5, bottom_pt=2.5, left_pt=9, right_pt=0)
    set_cell_borders(cell, left=(HEX_RED, 3.5))

    p1 = cell.paragraphs[0]
    set_paragraph_spacing(p1, before_pt=0, after_pt=1.5, line_spacing=1.08)
    r_tag = p1.add_run(prec["tag"])
    set_run_font(r_tag, FONT_MONO, 8.0, RGB_RED, bold=True, letter_spacing_pt=0.8)
    r_head = p1.add_run(f"  {prec['headline']}")
    set_run_font(r_head, FONT_SANS, 10.0, RGB_BLACK, bold=True)

    p2 = cell.add_paragraph()
    set_paragraph_spacing(p2, before_pt=0, after_pt=0, line_spacing=1.08)
    r_det = p2.add_run(prec["detail"])
    set_run_font(r_det, FONT_SANS, 8.5, RGB_MUTED)


def build_exercises_list(doc: Document, exercises: list[dict]) -> None:
    left_w = 2.35
    right_w = 5.15

    tbl = doc.add_table(rows=len(exercises), cols=2)
    set_table_fixed_widths(tbl, [left_w, right_w])
    set_table_borders(tbl, outer_hex=None, inner_hex=None)

    for idx, ex in enumerate(exercises):
        row = tbl.rows[idx]
        set_row_cant_split(row)
        set_row_min_height(row, 2.18)

        c_left, c_right = row.cells
        set_cell_width(c_left, left_w)
        set_cell_width(c_right, right_w)
        c_left.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        c_right.vertical_alignment = WD_ALIGN_VERTICAL.TOP
        set_cell_shading(c_left, HEX_WHITE)
        set_cell_shading(c_right, HEX_WHITE)
        set_cell_margins(c_left, top_pt=6, bottom_pt=6, left_pt=0, right_pt=8)
        set_cell_margins(c_right, top_pt=8, bottom_pt=6, left_pt=6, right_pt=0)
        set_cell_borders(c_left, bottom=(HEX_RULE, 0.5))
        set_cell_borders(c_right, bottom=(HEX_RULE, 0.5))

        # Left cell: Crisp illustration, zero caption, zero box
        img_path = ASSETS_DIR / ex["imageFile"]
        p_img = c_left.paragraphs[0]
        set_paragraph_spacing(p_img, before_pt=0, after_pt=0, align=WD_ALIGN_PARAGRAPH.CENTER)
        r_img = p_img.add_run()
        r_img.add_picture(str(img_path), width=Inches(1.98))

        # Line 1: Index + Exercise Title
        p_title = c_right.paragraphs[0]
        set_paragraph_spacing(p_title, before_pt=0, after_pt=2.5, line_spacing=1.08, keep_with_next=True)
        r_num = p_title.add_run(ex["num"])
        set_run_font(r_num, FONT_MONO, 9.5, RGB_MUTED, bold=True, letter_spacing_pt=0.6)
        r_sp = p_title.add_run("  ")
        set_run_font(r_sp, FONT_SANS, 10.5, RGB_BLACK)
        r_t = p_title.add_run(ex["title"])
        set_run_font(r_t, FONT_SANS, 10.5, RGB_BLACK, bold=True)

        # Line 2: Editable dosing line
        p_dose = c_right.add_paragraph()
        set_paragraph_spacing(p_dose, before_pt=0, after_pt=4.5, line_spacing=1.08, keep_with_next=True)
        r_dose = p_dose.add_run(ex["dosing"])
        set_run_font(r_dose, FONT_SANS, 8.5, RGB_BODY, bold=True)

        # Lines 3-4: 2 concise bullet cues
        for cue in ex["cues"]:
            p_cue = c_right.add_paragraph()
            set_paragraph_spacing(p_cue, before_pt=0, after_pt=2.5, line_spacing=1.08, keep_with_next=True)
            p_cue.paragraph_format.left_indent = Inches(0.13)
            p_cue.paragraph_format.first_line_indent = Inches(-0.13)
            r_bul = p_cue.add_run("\u2022 ")
            set_run_font(r_bul, FONT_SANS, 8.5, RGB_MUTED)
            r_txt = p_cue.add_run(cue)
            set_run_font(r_txt, FONT_SANS, 8.5, RGB_BODY)

        # Line 5: Progress cue
        p_prog = c_right.add_paragraph()
        set_paragraph_spacing(p_prog, before_pt=2.0, after_pt=5.0, line_spacing=1.08, keep_with_next=True)
        r_plbl = p_prog.add_run("Progress:")
        set_run_font(r_plbl, FONT_MONO, 7.5, RGB_MUTED, bold=True, letter_spacing_pt=0.4)
        r_ptxt = p_prog.add_run(f" {ex['progression']}")
        set_run_font(r_ptxt, FONT_SANS, 8.2, RGB_PROG)

        # Line 6: NOTES with right-aligned underscore leader tab stop
        # Usable width inside right cell: 5.15 in - (6 pt / 72) = 5.066 in
        p_notes = c_right.add_paragraph()
        set_paragraph_spacing(p_notes, before_pt=1.0, after_pt=0, line_spacing=1.15)
        p_notes.paragraph_format.tab_stops.add_tab_stop(
            Inches(5.04), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.LINES
        )
        r_nlbl = p_notes.add_run("NOTES: ")
        set_run_font(r_nlbl, FONT_MONO, 7.5, RGB_MUTED, bold=True, letter_spacing_pt=0.6)
        r_ntab = p_notes.add_run("\t")
        set_run_font(r_ntab, FONT_SANS, 8.5, RGB_SUBTLE)


def build_bottom_block(doc: Document) -> None:
    add_spacer(doc, 10.0)

    # ADDITIONAL NOTES: 3 crisp editable tab-leader lines (no heavy box)
    p_hdr = doc.add_paragraph()
    set_paragraph_spacing(p_hdr, before_pt=0, after_pt=4.0, line_spacing=1.0, keep_with_next=True)
    r_hdr = p_hdr.add_run("ADDITIONAL NOTES")
    set_run_font(r_hdr, FONT_MONO, 8.0, RGB_MUTED, bold=True, letter_spacing_pt=1.0)

    for line_idx in range(3):
        p_line = doc.add_paragraph()
        set_paragraph_spacing(
            p_line,
            before_pt=2.0,
            after_pt=6.0 if line_idx < 2 else 12.0,
            line_spacing=1.15,
            keep_with_next=(line_idx < 2),
        )
        p_line.paragraph_format.tab_stops.add_tab_stop(
            Inches(CONTENT_WIDTH_IN - 0.02), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.LINES
        )
        r_tab = p_line.add_run("\t")
        set_run_font(r_tab, FONT_SANS, 9.0, RGB_SUBTLE)

    # Ultra-compact 4-week tracker table (WK 01-WK 04 x MON-SUN)
    week_col_w = 0.85
    day_col_w = (CONTENT_WIDTH_IN - week_col_w) / 7.0  # 0.95 in each
    col_widths = [week_col_w] + [day_col_w] * 7
    headers = ["", "MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]

    ttbl = doc.add_table(rows=5, cols=8)
    set_table_fixed_widths(ttbl, col_widths)
    set_table_borders(ttbl, outer_hex=HEX_RULE, outer_pt=0.5, inner_hex=HEX_RULE, inner_pt=0.5)

    hrow = ttbl.rows[0]
    set_row_cant_split(hrow)
    set_row_min_height(hrow, 0.22)
    for c_idx, label in enumerate(headers):
        cell = hrow.cells[c_idx]
        set_cell_width(cell, col_widths[c_idx])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(cell, HEX_WHITE)
        set_cell_margins(cell, top_pt=2, bottom_pt=2, left_pt=4, right_pt=4)
        p = cell.paragraphs[0]
        set_paragraph_spacing(p, before_pt=0, after_pt=0, align=WD_ALIGN_PARAGRAPH.CENTER, keep_with_next=True)
        r = p.add_run(label)
        set_run_font(r, FONT_MONO, 7.5, RGB_MUTED, bold=True, letter_spacing_pt=0.8)

    for wk in range(1, 5):
        row = ttbl.rows[wk]
        set_row_cant_split(row)
        set_row_min_height(row, 0.24)
        for c_idx in range(8):
            cell = row.cells[c_idx]
            set_cell_width(cell, col_widths[c_idx])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_shading(cell, HEX_WHITE)
            set_cell_margins(cell, top_pt=2, bottom_pt=2, left_pt=4, right_pt=4)
            p = cell.paragraphs[0]
            if c_idx == 0:
                set_paragraph_spacing(p, before_pt=0, after_pt=0, align=WD_ALIGN_PARAGRAPH.LEFT)
                r = p.add_run(f"WK 0{wk}")
                set_run_font(r, FONT_MONO, 7.5, RGB_MUTED, bold=True, letter_spacing_pt=0.6)
            else:
                set_paragraph_spacing(p, before_pt=0, after_pt=0, align=WD_ALIGN_PARAGRAPH.CENTER)
                r = p.add_run("[  ]")
                set_run_font(r, FONT_MONO, 8.0, RGB_SUBTLE)


def build_document() -> Path:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))

    doc = Document()
    section = doc.sections[0]
    section.page_width = Inches(PAGE_WIDTH_IN)
    section.page_height = Inches(PAGE_HEIGHT_IN)
    section.top_margin = Inches(MARGIN_TB_IN)
    section.bottom_margin = Inches(MARGIN_TB_IN)
    section.left_margin = Inches(MARGIN_LR_IN)
    section.right_margin = Inches(MARGIN_LR_IN)
    section.header_distance = Inches(0.20)
    section.footer_distance = Inches(0.22)

    normal_style = doc.styles["Normal"]
    normal_style.font.name = FONT_SANS
    normal_style.font.size = Pt(9.0)
    normal_style.font.color.rgb = RGB_BODY

    configure_footer(doc, data)

    build_masthead(doc, data)
    add_spacer(doc, 2.0)
    build_patient_strip(doc, data)
    add_spacer(doc, 6.0)
    build_precaution_strip(doc, data)
    add_spacer(doc, 6.0)

    build_exercises_list(doc, data["exercises"])
    build_bottom_block(doc)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    doc.save(str(OUT_DOCX))
    return OUT_DOCX


if __name__ == "__main__":
    out = build_document()
    print(f"Generated: {out} ({out.stat().st_size} bytes)")
