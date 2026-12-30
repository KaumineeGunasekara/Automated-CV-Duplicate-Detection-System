"""Builds the PDF and Excel duplicate detection reports."""
import io
from datetime import datetime
from xml.sax.saxutils import escape

from openpyxl import Workbook
from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

NAVY, RED, AMBER, GREY = "1F2A44", "C0392B", "B7791F", "6B7280"
ROW_FILL = {"Likely duplicate": "FDE8E8", "Similar": "FEF3CD"}


def _clean(value):
    """Remove control characters that can sneak in from CV text."""
    return ILLEGAL_CHARACTERS_RE.sub("", str(value or ""))


def _yes(flag):
    return "Yes" if flag else "No"


# ---------------- PDF ----------------
def _p(text, size=8, color="111827", bold=False, align=0):
    style = ParagraphStyle("x", fontName="Helvetica-Bold" if bold else "Helvetica",
                           fontSize=size, leading=size * 1.3, alignment=align,
                           textColor=colors.HexColor("#" + color))
    return Paragraph(text, style)


def _footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.HexColor("#" + GREY))
    canvas.drawString(14 * mm, 9 * mm, "Confidential: contains candidate personal data")
    canvas.drawRightString(landscape(A4)[0] - 14 * mm, 9 * mm, f"Page {doc.page}")
    canvas.restoreState()


def _table(data, widths, extra=()):
    t = Table(data, colWidths=[w * mm for w in widths], repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#" + NAVY)),
        ("LINEBELOW", (0, 1), (-1, -1), 0.4, colors.HexColor("#D1D5DB")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        *extra,
    ]))
    return t


def _head(labels):
    return [_p(label, color="FFFFFF", bold=True) for label in labels]


def build_pdf(matches, candidates, n_duplicates, n_similar, show_all):
    out = io.BytesIO()
    doc = SimpleDocTemplate(out, pagesize=landscape(A4), leftMargin=14 * mm,
                            rightMargin=14 * mm, topMargin=12 * mm, bottomMargin=16 * mm,
                            title="CV Duplicate Detection Report")
    scope = "All CV pairs" if show_all else "Flagged pairs only"

    banner = Table([[_p("CV Duplicate Detection Report", 18, "FFFFFF", True)],
                    [_p(f"Generated {datetime.now():%d %B %Y, %H:%M} | {scope}", 9, "D1D5DB")]],
                   colWidths=[269 * mm])
    banner.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#" + NAVY)),
                                ("LEFTPADDING", (0, 0), (-1, -1), 12),
                                ("TOPPADDING", (0, 0), (-1, -1), 6),
                                ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))

    stats = [(len(candidates), "CVs uploaded", NAVY),
             (n_duplicates, "Likely duplicate pairs", RED),
             (n_similar, "Similar pairs", AMBER)]
    cards = Table([[[_p(str(n), 22, c, True, 1), _p(label, 9, GREY, align=1)]
                    for n, label, c in stats]], colWidths=[89.6 * mm] * 3)
    cards.setStyle(TableStyle(
        [("BOX", (i, 0), (i, 0), 1.2, colors.HexColor("#" + s[2])) for i, s in enumerate(stats)]
        + [("BOTTOMPADDING", (0, 0), (-1, -1), 8), ("TOPPADDING", (0, 0), (-1, -1), 8)]))

    story = [banner, Spacer(1, 5 * mm), cards, Spacer(1, 6 * mm),
             _p(scope, 12, NAVY, True), Spacer(1, 2 * mm)]

    if matches:
        data = [_head(["CV A", "CV B", "Text", "Name", "Email", "Phone",
                       "Score", "Flag", "Review"])]
        fills = []
        for row, m in enumerate(matches, start=1):
            a, b = m.candidate_a, m.candidate_b
            data.append([
                _p(f"<b>{escape(_clean(a.name))}</b><br/>{escape(_clean(a.filename))}"),
                _p(f"<b>{escape(_clean(b.name))}</b><br/>{escape(_clean(b.filename))}"),
                _p(f"{m.text_score:.1f}%"), _p(f"{m.name_score:.1f}%"),
                _p(_yes(m.email_match)), _p(_yes(m.phone_match)),
                _p(f"{m.final_score:.1f}%", 9, bold=True),
                _p(m.label, bold=True,
                   color={"Likely duplicate": RED, "Similar": AMBER}.get(m.label, GREY)),
                _p(m.review_status.capitalize()),
            ])
            if m.label in ROW_FILL:
                fills.append(("BACKGROUND", (0, row), (-1, row),
                              colors.HexColor("#" + ROW_FILL[m.label])))
        story.append(_table(data, [55, 55, 18, 18, 15, 15, 20, 45, 28], fills))
    else:
        story.append(_p("No pairs to show.", 10, GREY))

    people = [_head(["File", "Name", "Email", "Phone"])]
    for c in candidates:
        people.append([_p(escape(_clean(v)) or "-")
                       for v in (c.filename, c.name, c.email, c.phone)])
    story += [Spacer(1, 7 * mm), _p("Extracted candidate details", 12, NAVY, True),
              Spacer(1, 2 * mm), _table(people, [80, 70, 79, 40])]

    doc.build(story, onFirstPage=_footer, onLaterPages=_footer)
    return out.getvalue()


# ---------------- Excel ----------------
THIN = Side(style="thin", color="D1D5DB")


def _fill(color):
    return PatternFill("solid", fgColor=color)


def _sheet(ws, headers, rows, widths):
    ws.append(headers)
    for values in rows:
        ws.append([_clean(v) if isinstance(v, str) else v for v in values])
        for cell, value in zip(ws[ws.max_row], values):
            if isinstance(value, str):
                cell.data_type = "s"  # CV text is never run as a formula
    for row in ws.iter_rows():
        for cell in row:
            cell.font = Font(name="Arial", size=10)
            cell.border = Border(bottom=THIN)
            cell.alignment = Alignment(vertical="center")
    for cell in ws[1]:
        cell.font = Font(name="Arial", size=10, bold=True, color="FFFFFF")
        cell.fill = _fill(NAVY)
    for letter, width in zip("ABCDEFGHIJK", widths):
        ws.column_dimensions[letter].width = width
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    ws.page_setup.orientation = "landscape"
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToHeight = 0


def build_excel(matches, candidates, show_all):
    wb = Workbook()
    summary = wb.active
    summary.title = "Summary"

    pairs = wb.create_sheet("CV Pairs")
    _sheet(pairs,
           ["CV A file", "CV A name", "CV B file", "CV B name", "Text similarity",
            "Name similarity", "Email match", "Phone match", "Final score", "Flag",
            "Review status"],
           [[m.candidate_a.filename, m.candidate_a.name or "",
             m.candidate_b.filename, m.candidate_b.name or "",
             m.text_score / 100, m.name_score / 100,
             _yes(m.email_match), _yes(m.phone_match), m.final_score / 100,
             m.label, m.review_status.capitalize()] for m in matches],
           [28, 24, 28, 24, 16, 17, 14, 14, 13, 18, 15])
    for row in pairs.iter_rows(min_row=2):
        for i in (4, 5, 8):
            row[i].number_format = "0.0%"
        label = row[9].value
        if label in ROW_FILL:
            for cell in row:
                cell.fill = _fill(ROW_FILL[label])

    people = wb.create_sheet("Candidates")
    _sheet(people, ["File", "Name", "Email", "Phone"],
           [[c.filename, c.name or "", c.email or "", c.phone or ""] for c in candidates],
           [34, 30, 34, 20])

    summary.sheet_view.showGridLines = False
    summary.column_dimensions["A"].width = 34
    summary.column_dimensions["B"].width = 22
    summary.merge_cells("A1:B1")
    summary["A1"] = "CV Duplicate Detection Report"
    summary["A1"].font = Font(name="Arial", size=16, bold=True, color="FFFFFF")
    summary["A1"].fill = _fill(NAVY)
    summary["A1"].alignment = Alignment(horizontal="center", vertical="center")
    summary.row_dimensions[1].height = 34
    rows = [
        ("Generated", f"{datetime.now():%d %B %Y, %H:%M}", None),
        ("Report scope", "All CV pairs" if show_all else "Flagged pairs only", None),
        ("CVs uploaded", "=COUNTA(Candidates!A:A)-1", "E8ECF5"),
        ("Likely duplicate pairs", "=COUNTIF('CV Pairs'!J:J,\"Likely duplicate\")",
         ROW_FILL["Likely duplicate"]),
        ("Similar pairs", "=COUNTIF('CV Pairs'!J:J,\"Similar\")", ROW_FILL["Similar"]),
    ]
    for r, (label, value, color) in enumerate(rows, start=3):
        for col, content in ((1, label), (2, value)):
            cell = summary.cell(r, col, content)
            cell.font = Font(name="Arial", size=11, bold=col == 1)
            cell.border = Border(bottom=THIN)
            cell.alignment = Alignment(horizontal="left" if col == 1 else "right")
            if color:
                cell.fill = _fill(color)

    out = io.BytesIO()
    wb.save(out)
    return out.getvalue()