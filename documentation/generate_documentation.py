from pathlib import Path
import subprocess

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, Circle, Ellipse
from docx import Document
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parent
DIAGRAM_DIR = ROOT / "Project_Diagrams"
SCREENSHOT_DIR = ROOT / "Project_Screenshots"
DOCX_PATH = ROOT / "Total_Security_Project_Documentation.docx"
PDF_PATH = ROOT / "Total_Security_Project_Documentation.pdf"

NAVY = "17395C"
BLUE = "285B86"
CYAN = "1599B7"
PALE = "EAF2F8"
ALT = "F4F7FA"
TEXT = "202B36"
MUTED = "526271"
WHITE = "FFFFFF"
FONT = "Times New Roman"


def shade_cell(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_margins(cell, top=90, start=95, bottom=90, end=95):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for side, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{side}"))
        if node is None:
            node = OxmlElement(f"w:{side}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_repeat_table_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)


def set_keep_together(paragraph):
    paragraph.paragraph_format.keep_together = True


def add_field(paragraph, instruction, fallback=""):
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = f" {instruction} "
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    text = OxmlElement("w:t")
    text.text = fallback or "Updating field…"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run = paragraph.add_run()
    run._r.append(begin)
    run._r.append(instr)
    run._r.append(separate)
    run._r.append(text)
    run._r.append(end)
    return run


def set_run_font(run, size=12, bold=False, italic=False, color=TEXT):
    run.font.name = FONT
    run._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = RGBColor.from_string(color)


def add_body(doc, text, first_bold=None, italic=False, after=6):
    p = doc.add_paragraph(style="Normal")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing = 1.5
    if first_bold and text.startswith(first_bold):
        lead = p.add_run(first_bold)
        set_run_font(lead, 12, bold=True)
        tail = p.add_run(text[len(first_bold):])
        set_run_font(tail, 12, italic=italic)
    else:
        r = p.add_run(text)
        set_run_font(r, 12, italic=italic)
    set_keep_together(p)
    return p


def add_bullet_list(doc, items, numbered=False, size=12):
    style = "List Number" if numbered else "List Bullet"
    for item in items:
        p = doc.add_paragraph(style=style)
        p.paragraph_format.left_indent = Inches(0.28)
        p.paragraph_format.first_line_indent = Inches(-0.18)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing = 1.35
        r = p.add_run(item)
        set_run_font(r, size)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        set_keep_together(p)


def add_heading(doc, text, level=2):
    p = doc.add_paragraph(style=f"Heading {level}")
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    set_run_font(r, 16 if level == 1 else 14, bold=True, color=NAVY)
    return p


def add_table(doc, headers, rows, widths=None, font_size=9.5, repeat_header=True):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.autofit = False
    if widths:
        for i, width in enumerate(widths):
            table.columns[i].width = Inches(width)
    header = table.rows[0]
    if repeat_header:
        set_repeat_table_header(header)
    for i, title in enumerate(headers):
        cell = header.cells[i]
        if widths:
            cell.width = Inches(widths[i])
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        shade_cell(cell, NAVY)
        set_cell_margins(cell)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.0
        r = p.add_run(str(title))
        set_run_font(r, font_size, bold=True, color=WHITE)
    for row_index, values in enumerate(rows):
        cells = table.add_row().cells
        tr_pr = table.rows[-1]._tr.get_or_add_trPr()
        cant_split = OxmlElement("w:cantSplit")
        tr_pr.append(cant_split)
        for col_index, value in enumerate(values):
            cell = cells[col_index]
            if widths:
                cell.width = Inches(widths[col_index])
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            set_cell_margins(cell)
            if row_index % 2:
                shade_cell(cell, ALT)
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.05
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(str(value))
            set_run_font(r, font_size, color=TEXT)
    doc.add_paragraph().paragraph_format.space_after = Pt(1)
    return table


def add_caption(doc, text):
    p = doc.add_paragraph(style="Caption")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    set_run_font(r, 10.5, bold=True, color=NAVY)
    return p


def add_diagram(doc, filename, caption, explanation, width=6.55):
    path = DIAGRAM_DIR / filename
    if not path.exists():
        raise FileNotFoundError(f"Diagram not found: {path}")
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(0)
    p.add_run().add_picture(str(path), width=Inches(width))
    add_caption(doc, caption)
    add_body(doc, explanation, after=4)


def set_page(section, landscape=False):
    section.orientation = WD_ORIENT.LANDSCAPE if landscape else WD_ORIENT.PORTRAIT
    if landscape:
        section.page_width = Inches(11.69)
        section.page_height = Inches(8.27)
        section.left_margin = Inches(0.55)
        section.right_margin = Inches(0.55)
        section.top_margin = Inches(0.55)
        section.bottom_margin = Inches(0.55)
    else:
        section.page_width = Inches(8.27)
        section.page_height = Inches(11.69)
        section.left_margin = Inches(0.8)
        section.right_margin = Inches(0.8)
        section.top_margin = Inches(0.8)
        section.bottom_margin = Inches(0.75)
    section.header_distance = Inches(0.35)
    section.footer_distance = Inches(0.35)


def make_diagrams():
    DIAGRAM_DIR.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 10,
        "svg.fonttype": "none",
    })

    def canvas(name, size=(12, 5.8), title=None):
        fig, ax = plt.subplots(figsize=size)
        fig.patch.set_facecolor("#FFFFFF")
        ax.set_facecolor("#FFFFFF")
        ax.set_xlim(0, 12)
        ax.set_ylim(0, 6)
        ax.axis("off")
        if title:
            ax.text(0.25, 5.7, title, fontsize=15, color=f"#{NAVY}",
                    fontweight="bold", va="center")
        return fig, ax

    def box(ax, x, y, w, h, title, detail="", fill=f"#{PALE}", edge=f"#{BLUE}",
            title_color=f"#{NAVY}", title_size=10, detail_size=8.5):
        patch = FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.08,rounding_size=0.12",
            linewidth=1.5, edgecolor=edge, facecolor=fill
        )
        ax.add_patch(patch)
        if detail:
            ax.text(x + w / 2, y + h * 0.64, title, ha="center", va="center",
                    fontsize=title_size, fontweight="bold", color=title_color, wrap=True)
            ax.text(x + w / 2, y + h * 0.30, detail, ha="center", va="center",
                    fontsize=detail_size, color=f"#{MUTED}", wrap=True)
        else:
            ax.text(x + w / 2, y + h / 2, title, ha="center", va="center",
                    fontsize=title_size, fontweight="bold", color=title_color, wrap=True)

    def arrow(ax, start, end, label="", rad=0.0, color=f"#{CYAN}", label_offset=(0, 0)):
        ax.annotate(
            "", xy=end, xytext=start,
            arrowprops=dict(arrowstyle="-|>", lw=1.6, color=color,
                            connectionstyle=f"arc3,rad={rad}")
        )
        if label:
            mx, my = (start[0] + end[0]) / 2 + label_offset[0], (start[1] + end[1]) / 2 + label_offset[1]
            ax.text(mx, my, label, fontsize=8, color=f"#{MUTED}",
                    ha="center", va="center",
                    bbox=dict(facecolor="white", edgecolor="none", pad=1.0))

    def save(fig, stem):
        fig.tight_layout(pad=0.6)
        fig.savefig(DIAGRAM_DIR / f"{stem}.png", dpi=210, bbox_inches="tight",
                    facecolor="white")
        fig.savefig(DIAGRAM_DIR / f"{stem}.svg", bbox_inches="tight",
                    facecolor="white")
        plt.close(fig)

    # ER: source database contains one table and no foreign-key relationships.
    fig, ax = canvas("er", size=(9.5, 5.2))
    x, y, w, h = 3.25, 0.55, 5.5, 4.7
    ax.add_patch(Rectangle((x, y), w, h, facecolor="white",
                           edgecolor=f"#{NAVY}", linewidth=2))
    ax.add_patch(Rectangle((x, y + h - 0.72), w, 0.72,
                           facecolor=f"#{NAVY}", edgecolor=f"#{NAVY}"))
    ax.text(x + w / 2, y + h - 0.36, "USERS", color="white",
            fontsize=14, fontweight="bold", ha="center", va="center")
    data = [
        ("PK", "id", "INTEGER  ·  AUTOINCREMENT"),
        ("", "name", "TEXT  ·  NOT NULL"),
        ("UQ", "email", "TEXT  ·  NOT NULL  ·  UNIQUE"),
        ("", "password_hash", "TEXT  ·  NOT NULL"),
    ]
    for i, (key, field, typ) in enumerate(data):
        yy = y + h - 1.48 - i * 0.76
        ax.plot([x, x + w], [yy - 0.28, yy - 0.28], color="#D9E1E9", lw=0.8)
        ax.text(x + 0.35, yy, key, fontsize=9, color=f"#{CYAN}",
                fontweight="bold", va="center")
        ax.text(x + 1.0, yy, field, fontsize=10, color=f"#{TEXT}",
                fontweight="bold", va="center")
        ax.text(x + 2.7, yy, typ, fontsize=9, color=f"#{MUTED}", va="center")
    ax.text(6, 0.2, "No other tables or foreign-key relationships were found.",
            ha="center", color=f"#{MUTED}", fontsize=9)
    save(fig, "er_users")

    # Context-level data-flow diagram.
    fig, ax = canvas("context", size=(12, 6))
    box(ax, 4.45, 2.3, 3.1, 1.55, "TOTAL SECURITY", "PHP web application",
        fill=f"#{NAVY}", edge=f"#{CYAN}", title_color="#FFFFFF",
        title_size=13, detail_size=9)
    box(ax, 0.35, 2.45, 2.4, 1.25, "User", "Forms, requests, results")
    box(ax, 9.15, 4.45, 2.35, 1.0, "SQLite", "users table")
    box(ax, 9.15, 3.05, 2.35, 1.0, "VirusTotal", "SHA-256 report lookup")
    box(ax, 9.15, 1.62, 2.35, 1.0, "XposedOrNot", "Email breach lookup")
    box(ax, 9.15, 0.25, 2.35, 1.0, "SMTP service", "OTP delivery")
    arrow(ax, (2.8, 3.2), (4.35, 3.2), "HTTP form data", label_offset=(0, 0.18))
    arrow(ax, (4.35, 2.72), (2.8, 2.72), "Rendered response", label_offset=(0, -0.18))
    arrow(ax, (7.65, 3.38), (9.08, 4.75), "Account records", rad=-0.05, label_offset=(0.12, 0.12))
    arrow(ax, (7.65, 3.17), (9.08, 3.53), "File hash", label_offset=(0.05, 0.16))
    arrow(ax, (7.65, 2.85), (9.08, 2.12), "Email query", label_offset=(0.12, -0.1))
    arrow(ax, (7.45, 2.4), (9.08, 0.75), "OTP email", rad=0.08, label_offset=(0.12, -0.12))
    save(fig, "dfd_context")

    # Level 1 DFD showing the major PHP processes and data store / integrations.
    fig, ax = canvas("level1", size=(12, 6.2))
    box(ax, 0.3, 2.55, 1.75, 1.05, "User", "Browser")
    box(ax, 2.75, 4.05, 2.45, 1.0, "1.0  Accounts", "Register, OTP, login")
    box(ax, 2.75, 2.55, 2.45, 1.0, "2.0  Profile", "Read / update / delete")
    box(ax, 2.75, 0.85, 2.45, 1.0, "3.0  Password tools", "Generate / evaluate")
    box(ax, 6.1, 2.55, 2.3, 1.0, "4.0  External checks", "Hash and email queries")
    box(ax, 9.55, 4.25, 2.05, 0.9, "D1  SQLite", "users")
    box(ax, 9.55, 2.8, 2.05, 0.9, "VirusTotal", "Hash report")
    box(ax, 9.55, 1.35, 2.05, 0.9, "XposedOrNot", "Breach results")
    box(ax, 6.1, 0.55, 2.3, 0.9, "SMTP / PHPMailer", "Verification OTP")
    arrow(ax, (2.05, 3.2), (2.65, 4.5), "Account actions", rad=-0.1)
    arrow(ax, (2.05, 3.08), (2.65, 3.08), "Profile")
    arrow(ax, (2.05, 2.9), (2.65, 1.35), "Tool inputs", rad=0.1)
    arrow(ax, (5.2, 4.65), (9.45, 4.7), "User row")
    arrow(ax, (5.2, 3.25), (9.45, 4.48), "Profile query", rad=-0.12)
    arrow(ax, (5.2, 3.02), (6.0, 3.02), "Hash / email")
    arrow(ax, (8.4, 3.25), (9.45, 3.28), "SHA-256")
    arrow(ax, (8.4, 2.85), (9.45, 1.82), "Email")
    arrow(ax, (4.95, 4.05), (6.2, 1.45), "OTP request", rad=0.15)
    save(fig, "dfd_level1")

    # Use-case diagram with actual actors and available actions.
    fig, ax = canvas("use case", size=(12, 6.2))
    boundary = FancyBboxPatch((2.25, 0.4), 7.05, 5.1,
                              boxstyle="round,pad=0.08,rounding_size=0.08",
                              facecolor="#FBFCFE", edgecolor=f"#{BLUE}", linewidth=1.8)
    ax.add_patch(boundary)
    ax.text(5.78, 5.25, "TOTAL SECURITY SYSTEM", ha="center", va="center",
            color=f"#{NAVY}", fontsize=11, fontweight="bold")
    cases = [
        (4.75, "Register / verify email"),
        (4.10, "Log in"),
        (3.45, "Manage profile"),
        (2.80, "Generate password"),
        (2.15, "Check password rules"),
        (1.50, "Check file hash"),
        (0.85, "Check email breaches"),
    ]
    ellipse_center = 5.80
    ellipse_width = 4.65
    ellipse_left = ellipse_center - ellipse_width / 2
    for cy, label in cases:
        c = Ellipse((ellipse_center, cy), ellipse_width, 0.48,
                    facecolor=f"#{PALE}", edgecolor=f"#{CYAN}", linewidth=1.2)
        ax.add_patch(c)
        ax.text(ellipse_center, cy, label, ha="center", va="center",
                color=f"#{TEXT}", fontsize=8.5)
    ax.add_patch(Circle((0.95, 3.3), 0.2, fill=False, edgecolor=f"#{NAVY}", lw=1.5))
    ax.plot([0.95, 0.95], [3.1, 2.45], color=f"#{NAVY}", lw=1.5)
    ax.plot([0.62, 1.28], [2.78, 2.78], color=f"#{NAVY}", lw=1.5)
    ax.plot([0.95, 0.67], [2.45, 2.0], color=f"#{NAVY}", lw=1.5)
    ax.plot([0.95, 1.23], [2.45, 2.0], color=f"#{NAVY}", lw=1.5)
    ax.text(0.95, 1.66, "User", ha="center", color=f"#{NAVY}", fontweight="bold")
    ax.plot([1.28, 2.55], [2.78, 2.78], color=f"#{BLUE}", lw=1.2)
    ax.plot([2.55, 2.55], [0.85, 4.75], color=f"#{BLUE}", lw=1.2)
    for cy, _ in cases:
        ax.plot([2.55, ellipse_left], [cy, cy], color=f"#{BLUE}", lw=1.0)
    box(ax, 9.65, 4.05, 2.15, 0.82, "SMTP", "OTP email", title_size=9, detail_size=8)
    box(ax, 9.65, 2.55, 2.15, 0.82, "VirusTotal", "File hash", title_size=9, detail_size=8)
    box(ax, 9.65, 1.05, 2.15, 0.82, "XposedOrNot", "Email lookup", title_size=9, detail_size=8)
    arrow(ax, (ellipse_center + ellipse_width / 2, 4.75), (9.55, 4.45),
          "OTP email", color=f"#{CYAN}", label_offset=(0, 0.16))
    arrow(ax, (ellipse_center + ellipse_width / 2, 1.50), (9.55, 2.95),
          "SHA-256", color=f"#{CYAN}", label_offset=(0.02, 0.15))
    arrow(ax, (ellipse_center + ellipse_width / 2, 0.85), (9.55, 1.45),
          "Email", color=f"#{CYAN}", label_offset=(0, 0.13))
    save(fig, "use_case")

    # Layered architecture.
    fig, ax = canvas("architecture", size=(12, 5.8))
    box(ax, 0.35, 2.55, 2.3, 1.35, "Browser", "HTML forms and CSS")
    box(ax, 3.35, 2.55, 2.45, 1.35, "XAMPP / Apache", "PHP page controller")
    box(ax, 6.55, 2.55, 2.45, 1.35, "PHP modules", "Handlers, PDO, cURL")
    box(ax, 10.0, 4.55, 1.75, 0.82, "SQLite", "users")
    box(ax, 10.0, 3.15, 1.75, 0.82, "VirusTotal", "SHA-256")
    box(ax, 10.0, 1.75, 1.75, 0.82, "XposedOrNot", "Email")
    box(ax, 10.0, 0.35, 1.75, 0.82, "PHPMailer", "SMTP / OTP")
    arrow(ax, (2.7, 3.38), (3.25, 3.38), "HTTP", label_offset=(0, 0.22))
    arrow(ax, (5.85, 3.38), (6.45, 3.38), "PHP route", label_offset=(0, 0.22))
    arrow(ax, (9.05, 3.55), (9.9, 4.9), "PDO", label_offset=(0.02, 0.16))
    arrow(ax, (9.05, 3.35), (9.9, 3.56), "Hash", label_offset=(0, 0.2))
    arrow(ax, (9.05, 3.05), (9.9, 2.16), "Email", label_offset=(0.02, 0.12))
    arrow(ax, (8.65, 2.48), (9.9, 0.76), "OTP", rad=0.0, label_offset=(0.1, -0.02))
    ax.text(4.95, 4.65, "Requests, processing and rendered responses", ha="center",
            fontsize=9, color=f"#{MUTED}")
    save(fig, "system_architecture")

    # Main workflow with the profile branch.
    fig, ax = canvas("workflow", size=(12, 5.8))
    steps = [
        (0.25, "Register", "Input checks"),
        (2.65, "OTP", "6 digits · 5 min"),
        (5.05, "Login", "Session"),
        (7.45, "Select module", "Tool or profile"),
        (9.85, "View result", "Rendered response"),
    ]
    for x, title, detail in steps:
        box(ax, x, 3.15, 1.75, 1.15, title, detail, title_size=9, detail_size=7.5)
    for i in range(len(steps) - 1):
        arrow(ax, (steps[i][0] + 1.82, 3.72), (steps[i + 1][0] - 0.08, 3.72))
    box(ax, 7.2, 0.85, 2.35, 1.05, "Profile path", "Email / password / delete",
        fill="#F4F7FA", title_size=9, detail_size=7.5)
    arrow(ax, (8.32, 3.08), (8.32, 2.0), "Optional")
    box(ax, 10.0, 0.85, 1.85, 1.05, "External results", "VT / XON",
        fill="#F4F7FA", title_size=9, detail_size=7.5)
    arrow(ax, (10.7, 3.08), (10.85, 2.0), "where needed")
    save(fig, "workflow")


def set_document_styles(doc):
    normal = doc.styles["Normal"]
    normal.font.name = FONT
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    normal.font.size = Pt(12)
    normal.font.color.rgb = RGBColor.from_string(TEXT)
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_after = Pt(6)
    for style_name, size in (("Heading 1", 16), ("Heading 2", 14)):
        style = doc.styles[style_name]
        style.font.name = FONT
        style._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor.from_string(NAVY)
        style.paragraph_format.space_before = Pt(7)
        style.paragraph_format.space_after = Pt(5)
        style.paragraph_format.keep_with_next = True
    caption = doc.styles["Caption"]
    caption.font.name = FONT
    caption._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    caption.font.size = Pt(10)


def add_header_footer(section, first=False):
    section.different_first_page_header_footer = first
    header = section.header
    p = header.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run("TOTAL SECURITY  |  PROJECT DOCUMENTATION")
    set_run_font(r, 8.5, color=MUTED)
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    r = p.add_run("BCA PROJECT  •  ")
    set_run_font(r, 8.5, color=MUTED)
    add_field(p, "PAGE", "1")


def add_chapter(doc, number, title):
    doc.add_page_break()
    return add_heading(doc, f"CHAPTER {number}: {title.upper()}", level=1)


def add_figure_pair_break(doc, index):
    if index % 2 == 0:
        doc.add_page_break()


def build_report():
    make_diagrams()
    doc = Document()
    set_document_styles(doc)
    section = doc.sections[0]
    set_page(section)
    add_header_footer(section, first=True)
    doc.core_properties.title = "Total Security — BCA Project Documentation"
    doc.core_properties.subject = "Implementation-based project report"
    doc.core_properties.author = "[Student Name]"
    doc.core_properties.keywords = "Total Security, PHP, SQLite, BCA, documentation"

    # Cover page
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(55)
    r = p.add_run("BACHELOR OF COMPUTER APPLICATIONS\nTHIRD-YEAR PROJECT REPORT")
    set_run_font(r, 14, bold=True, color=NAVY)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(34)
    r = p.add_run("TOTAL SECURITY")
    set_run_font(r, 28, bold=True, color=NAVY)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(5)
    r = p.add_run("A PHP-Based Security Analysis Platform")
    set_run_font(r, 16, color=CYAN)
    doc.add_paragraph()
    cover_rows = [
        ("Student Name", "[Student Name]"),
        ("Enrollment Number", "[Enrollment Number]"),
        ("College Name", "[College Name]"),
        ("Department", "[Department]"),
        ("University", "[University]"),
        ("Project Guide", "[Project Guide]"),
        ("Academic Year", "[Academic Year]"),
    ]
    table = doc.add_table(rows=0, cols=2)
    table.style = "Table Grid"
    table.autofit = False
    for label, value in cover_rows:
        cells = table.add_row().cells
        cells[0].width, cells[1].width = Inches(2.4), Inches(3.75)
        shade_cell(cells[0], PALE)
        for cell, text, bold in ((cells[0], label, True), (cells[1], value, False)):
            set_cell_margins(cell, top=130, start=150, bottom=130, end=150)
            r = cell.paragraphs[0].add_run(text)
            set_run_font(r, 12, bold=bold, color=NAVY if bold else TEXT)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(24)
    r = p.add_run("Submitted in partial fulfilment of the requirements for the BCA degree")
    set_run_font(r, 11, italic=True, color=MUTED)

    # Abstract
    doc.add_page_break()
    add_heading(doc, "ABSTRACT", level=1)
    add_body(
        doc,
        "Total Security is a server-rendered PHP web application developed as a BCA "
        "third-year project. It combines account registration, email OTP verification, "
        "login and profile management with four security tools: a password generator, "
        "a rule-based password-strength checker, a file-hash reputation lookup and an "
        "email-breach lookup. The application uses HTML and CSS for its interface, "
        "XAMPP/Apache for local hosting, PDO with SQLite for its user store, and "
        "PHPMailer for SMTP-based OTP delivery. Its two external checks call VirusTotal "
        "using a SHA-256 file hash and XposedOrNot using an email address."
    )
    add_body(
        doc,
        "This report is based on the source code, the SQLite schema and screenshots "
        "captured from the running local application. The database contains one "
        "persistent table, users. No stored scan history or separate dashboard page "
        "was found. Testing distinguishes executed safe demonstrations from test cases "
        "that remain proposed; real registration email delivery and account-changing "
        "operations were not exercised. Screenshots use blank forms or safe sample "
        "inputs, and any generated password value is hidden."
    )
    add_body(
        doc,
        "The implementation demonstrates practical use of form validation, password "
        "hashing, prepared database queries, sessions, OTP expiry, and external API "
        "requests. The report also documents limitations visible in the source, "
        "including the file checker's lookup-only behavior, simple password rules, "
        "network dependence and security hardening that should precede production use."
    )

    # Contents pages
    doc.add_page_break()
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = title.add_run("TABLE OF CONTENTS")
    set_run_font(r, 16, bold=True, color=NAVY)
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.0
    add_field(p, 'TOC \\o "1-2" \\h \\z \\u', "Open in Word and update the table if it is blank.")
    add_body(
        doc,
        "The contents field is generated from the chapter and section heading styles. "
        "It is refreshed by Microsoft Word when this report is exported.",
        italic=True, after=4
    )

    # CHAPTER 1
    add_chapter(doc, 1, "Introduction")
    add_heading(doc, "1.1 Project Profile", 2)
    add_body(
        doc,
        "Total Security is a small web application that places several basic security "
        "activities behind a single account-based interface. The landing route opens "
        "the Password Generator by default; source inspection did not find a separate "
        "dashboard module. The navigation also provides Password Strength, File "
        "Checker and Email Breach Checker pages."
    )
    add_body(
        doc,
        "The project addresses a practical usability problem: a student or ordinary "
        "computer user may need to create a stronger password, assess simple password "
        "rules, look up a file hash, or check an email against known breach records. "
        "Without a central starting point these actions are commonly performed in "
        "separate tools or services. Total Security demonstrates how a single PHP "
        "application can connect these tasks while keeping a small local account store."
    )
    add_body(
        doc,
        "The intended users are registered users who want a convenient learning and "
        "demonstration interface. The project is suitable for local college "
        "demonstration and development. It is not presented as a replacement for "
        "dedicated endpoint security, a password manager, incident response, or a "
        "comprehensive security audit."
    )
    add_body(
        doc,
        "At a high level, the browser sends form requests to PHP pages hosted by "
        "Apache in XAMPP. PHP validates the request, reads or updates the SQLite "
        "users table where needed, and calls the configured external service for "
        "file-hash or email checks. The resulting page is rendered back to the browser. "
        "Email verification uses a six-digit OTP stored temporarily in the PHP session."
    )
    add_heading(doc, "1.2 Objectives of the Project", 2)
    add_body(doc, "The objectives below are derived from implemented routes and handlers:")
    add_bullet_list(doc, [
        "Provide a registration and login flow that associates an account with an email address.",
        "Verify registration email ownership with a short-lived, six-digit one-time code.",
        "Allow a signed-in user to view profile details, change the email or password, and request account deletion.",
        "Generate a random password from user-selected character groups and a chosen length.",
        "Explain password composition using five visible rules rather than an opaque label.",
        "Calculate a SHA-256 hash for a submitted file and look up an existing VirusTotal report.",
        "Check a syntactically valid email address against the XposedOrNot breach-check service.",
        "Demonstrate database use, server-side form handling and external-service integration in a college project."
    ])
    add_body(
        doc,
        "The word “security” in the project name describes the domain of these tools; "
        "it does not imply that every input is scanned, every password is evaluated "
        "against breach corpuses, or that the system is hardened for internet deployment."
    )

    # CHAPTER 2
    add_chapter(doc, 2, "Environment Description")
    add_heading(doc, "2.1 Hardware and Software Requirements", 2)
    add_body(
        doc,
        "The application was inspected in a Windows/XAMPP environment. The figures "
        "below are practical local-development estimates, not benchmark results or "
        "formal minimums declared by the source project."
    )
    add_table(doc, ["Requirement", "Minimum planning estimate", "Recommended planning estimate", "Notes"], [
        ("Processor", "Dual-core, 2 GHz class", "Modern four-core CPU", "Suitable for Apache, PHP and a browser."),
        ("RAM", "4 GB", "8 GB or more", "More memory helps when running an editor and several browser tabs."),
        ("Storage", "2 GB free for tools and project", "5 GB free", "Excludes operating system and unrelated development tools."),
        ("Display", "1366 × 768", "1920 × 1080", "A larger display makes forms and reports easier to review."),
        ("Network", "Internet access for API/SMTP modules", "Stable broadband", "Local pages can render without external services; lookups cannot."),
        ("Other hardware", "Keyboard, pointing device", "Same", "No dedicated GPU or security hardware is required."),
    ], [1.0, 1.65, 1.65, 2.25], 8.4)
    add_table(doc, ["Software", "Minimum / observed", "Recommended or requirement"], [
        ("Operating system", "Windows environment used for this review", "A supported Windows release for the chosen XAMPP build."),
        ("Web server", "XAMPP / Apache; observed Apache 2.4.58", "A maintained XAMPP installation with Apache enabled."),
        ("PHP", "Observed PHP CLI 8.2.12; project uses PHP 8 features", "PHP 8.x with PDO SQLite, cURL, sessions and file uploads enabled."),
        ("Database", "SQLite through PDO; one local .db file", "Keep database and backups in a protected local directory."),
        ("Mail library", "Bundled PHPMailer 7.4.1", "Use current maintained PHPMailer and protected SMTP configuration."),
        ("Browser", "Modern browser; Microsoft Edge used for capture", "Current Chrome, Edge or Firefox with HTML form support."),
        ("Code editor", "Not identifiable from application source", "Any editor; VS Code is a suitable optional choice."),
        ("External connectivity", "Required for VirusTotal, XposedOrNot and SMTP", "Allow outbound HTTPS and the configured SMTP connection."),
    ], [1.1, 2.4, 3.05], 8.4)
    add_heading(doc, "2.2 Technology Used", 2)
    add_table(doc, ["Technology", "Observed role in this project"], [
        ("PHP", "Routes requests, validates server-side input, manages sessions, performs hashing and renders HTML."),
        ("HTML", "Defines forms, input controls, navigation, labels and the rendered page structure."),
        ("CSS", "Provides the dark theme, layout, navigation and responsive adjustments. No separate JavaScript files were found."),
        ("JavaScript", "Only an inline browser confirmation is used before the account-deletion form is submitted."),
        ("XAMPP / Apache", "Runs the local PHP application over HTTP during development and demonstration."),
        ("SQLite / PDO", "Stores users locally; PHP opens the database with PDO and uses prepared statements for account queries."),
        ("PHPMailer", "Sends the registration OTP through SMTP using STARTTLS on the configured port."),
        ("VirusTotal API v3", "The code requests a file report by SHA-256 using the /api/v3/files/{hash} endpoint and an API key."),
        ("XposedOrNot API", "The code calls its email-check endpoint and parses the JSON response for breach names."),
    ], [1.65, 4.9], 9)
    add_body(
        doc,
        "The HTML is rendered by PHP templates rather than a separate JavaScript single-page application. "
        "The UI styling is split across client/styles files, while page components and request handlers "
        "are split across client/pages and client/components."
    )

    # CHAPTER 3
    add_chapter(doc, 3, "Existing System")
    add_heading(doc, "3.1 System Components", 2)
    add_body(
        doc,
        "Before a combined interface is available, users generally carry out these "
        "activities with separate browser pages, local utilities or operating-system "
        "tools. The following table describes common approaches at a general level; "
        "it is not a comparative test of any named product."
    )
    add_table(doc, ["Activity", "Common separate approach", "What Total Security brings together"], [
        ("Password generation", "Use a password manager, browser feature or generator website.", "A form to choose length and allowed character groups."),
        ("Strength feedback", "Use a separate checker or follow a personal checklist.", "Five visible composition rules and a Weak/Medium/Strong label."),
        ("File reputation", "Upload or hash a file in a separate scanning service.", "Local SHA-256 calculation followed by a report lookup."),
        ("Breach check", "Visit a breach-notification service and enter an email.", "An email field and a rendered response from XposedOrNot."),
        ("Account details", "Manage credentials separately from the security tools.", "Registration, login and a profile page within the same app."),
    ], [1.25, 2.55, 2.75], 8.8)
    add_heading(doc, "3.2 Drawbacks of Existing System", 2)
    add_body(
        doc,
        "Using unrelated tools can require the user to remember different page locations, "
        "repeat data entry, and switch context between password assistance, file reputation "
        "and email checks. Separate tools may also explain results differently. These are "
        "general usability observations, not claims that all existing products have the same limits."
    )
    add_body(
        doc,
        "A single interface can make the learning path easier to follow, but it does not "
        "remove the need to understand each service's scope. In this implementation, a "
        "file is represented to VirusTotal by its SHA-256 hash; an email address is sent "
        "to XposedOrNot for the requested check. Both are external data disclosures and "
        "should be considered before using non-test data."
    )
    add_body(
        doc,
        "The project also illustrates the trade-off of centralization: one local application "
        "can make several tasks convenient, but its availability depends on the local PHP "
        "server and on external APIs or SMTP being reachable. A single interface is not "
        "evidence that the connected services share data or that their results are exhaustive."
    )

    # CHAPTER 4
    add_chapter(doc, 4, "System Planning")
    add_heading(doc, "4.1 Feasibility Study", 2)
    add_body(
        doc,
        "Feasibility is assessed against the actual scope and the inspected local environment. "
        "No formal budget, project schedule or user-interview record was found in the project folder."
    )
    add_table(doc, ["Area", "Assessment", "Evidence / qualification"], [
        ("Technical", "Feasible for a local academic prototype.", "XAMPP/Apache, PHP 8.2.12, PDO SQLite and the running browser pages were observed. External checks need credentials and network access."),
        ("Economic", "Likely low-cost for local development.", "The project uses PHP, SQLite and XAMPP. Hosting, SMTP and API plan costs depend on current provider terms and were not established."),
        ("Operational", "Manageable for a student demonstration.", "The interface uses ordinary browser forms. Account registration depends on configured email delivery."),
        ("Schedule", "A bounded feature set is suitable for semester work.", "No dated plan or effort log was found. Any project duration must be supplied by the student; no completion schedule is claimed here."),
    ], [1.0, 2.1, 3.45], 8.8)
    add_heading(doc, "4.2 Requirement Analysis and Data Gathering", 2)
    add_body(
        doc,
        "Requirements in this report were reconstructed from the page router, PHP page "
        "templates, request handlers, API configuration files and SQLite schema. The "
        "project directory did not contain a formal requirements specification or "
        "stakeholder interview notes. Therefore, the lists below describe source-backed "
        "requirements rather than a claimed interview process."
    )
    add_table(doc, ["ID", "Functional requirement", "Source-backed behavior"], [
        ("FR-01", "Register an account", "Validate name/email and matching password fields; check duplicate email; start OTP flow."),
        ("FR-02", "Verify email", "Accept a six-digit OTP, reject mismatch/expiry, then insert the account."),
        ("FR-03", "Authenticate", "Find user by email, verify password hash and start a session."),
        ("FR-04", "Manage profile", "View details; change email/password; delete the account."),
        ("FR-05", "Generate password", "Select character groups and length; generate from the combined pool."),
        ("FR-06", "Check password rules", "Score length, uppercase, lowercase, number and symbol; label result."),
        ("FR-07", "Check file hash", "Upload a file or enter a SHA-256 hash; retrieve a VirusTotal report if present."),
        ("FR-08", "Check email breaches", "Validate email format, call XposedOrNot and display returned names."),
    ], [0.62, 1.55, 4.38], 8.5)
    add_table(doc, ["Requirement type", "Requirements / observations"], [
        ("User", "A browser user needs clear forms, feedback, and an account for protected tool submissions."),
        ("Non-functional", "Readable form labels, server-side processing, local persistence, useful errors and responsive navigation are observed design goals; no measured latency target was found."),
        ("System", "PHP with sessions, PDO SQLite, cURL, file uploads, Apache/XAMPP, a browser, writable session storage and the project database."),
        ("Data", "Persistent data is limited to user id, name, email and password hash. OTP state is temporary session data. No scan-history table was found."),
        ("External API", "Outbound request to VirusTotal by hash; outbound request to XposedOrNot by email; SMTP delivery for OTP. Valid service configuration and network access are required."),
    ], [1.35, 5.2], 8.8)
    add_body(
        doc,
        "Availability, data retention and response time for external services are controlled "
        "by those services and the network. The application does not persist the breach or "
        "file-check results in the SQLite schema observed during this review."
    )

    # CHAPTER 5
    add_chapter(doc, 5, "Proposed System")
    add_heading(doc, "5.1 Scope", 2)
    add_body(
        doc,
        "The proposed system is the implemented Total Security web application running "
        "locally through XAMPP. Its scope includes account creation and authentication, "
        "email OTP verification, profile actions, a password generator, a five-rule "
        "password checker, a VirusTotal hash lookup and an XposedOrNot email-breach lookup."
    )
    add_body(
        doc,
        "The intended user is an individual using a modern browser for a demonstration or "
        "basic security check. The current database is local and stores account information "
        "only. The application does not provide team administration, roles, scan-history "
        "analytics, continuous monitoring, malware removal or incident response."
    )
    add_heading(doc, "5.2 Objectives", 2)
    add_bullet_list(doc, [
        "Offer a single starting point for the implemented password and exposure tools.",
        "Require a signed-in session for tool submissions and the profile page.",
        "Keep account password verification separate from the password-strength heuristic.",
        "Show source-service results in an understandable page rather than claiming an independent scan.",
        "Demonstrate a small relational data model and integration with external services."
    ])
    add_heading(doc, "5.3 Constraints", 2)
    add_table(doc, ["Constraint", "Effect on the system"], [
        ("Internet and service availability", "VirusTotal, XposedOrNot and SMTP features cannot return current results without reachable services."),
        ("API policy / credentials", "VirusTotal calls require a configured API key; service limits and terms are external and can change."),
        ("Report-only file lookup", "The project requests a report by SHA-256. It does not submit the file contents to VirusTotal for a new scan."),
        ("Local server", "The observed deployment uses XAMPP/Apache and SQLite; production hosting would require separate deployment hardening."),
        ("Simple password score", "Five composition checks do not measure breached-password status, entropy or resistance to guessing."),
        ("Security controls", "CSRF checks are visible on registration and profile forms, not consistently across all POST forms. The password-check page also reflects its input without HTML escaping."),
        ("Initialization script", "database/setup.php drops and recreates the users table if executed; it must not be run against data that should be retained."),
        ("No history", "The database has no file/email check history, audit records or user security dashboard."),
    ], [1.5, 5.05], 8.6)
    add_heading(doc, "5.4 Expected Advantages", 2)
    add_bullet_list(doc, [
        "Centralizes several small security activities in one interface.",
        "Makes the selected password character groups and strength rules visible to the user.",
        "Uses password_hash/password_verify and prepared PDO queries for account credential handling.",
        "Shows both the data used for the file lookup and whether a known report was found.",
        "Presents a direct email-breach lookup response and distinguishes service failure from a valid response.",
        "Provides an understandable basis for future work such as history, safer configuration and stronger request controls."
    ])

    # CHAPTER 6
    add_chapter(doc, 6, "System Design")
    add_heading(doc, "6.1 ER Diagrams", 2)
    add_body(
        doc,
        "The SQLite database was inspected through its schema only; no existing user "
        "records were included in this report. It contains one table named users. There "
        "are no additional entities, foreign keys or relationship paths in the inspected schema."
    )
    add_diagram(
        doc, "er_users.png", "Figure 6.1. ER diagram derived from the SQLite users table.",
        "The id field is the auto-incrementing primary key. Email is required and unique. "
        "The password_hash field stores a password hash rather than a plaintext password. "
        "The single-table model means there are no persistent relationships between users "
        "and tool results."
    )
    add_heading(doc, "6.2 DFD or Use Case", 2)
    add_body(
        doc,
        "The diagrams below show the actual browser, PHP application, SQLite store, and "
        "external services. Arrows label the data exchanged; the file integration passes "
        "the SHA-256 hash to the report endpoint, not the uploaded file contents."
    )
    add_diagram(
        doc, "dfd_context.png", "Figure 6.2. Context-level data-flow diagram.",
        "At the context level, the user submits browser forms and receives rendered pages. "
        "The application reads or writes the users table, requests a file report or email "
        "breach lookup, and asks the configured SMTP service to deliver an OTP."
    )
    doc.add_page_break()
    add_diagram(
        doc, "dfd_level1.png", "Figure 6.3. Level 1 data-flow diagram.",
        "The major processes separate account/OTP handling, profile actions, local password "
        "tools and external checks. The SQLite store is used for account records; external "
        "services are contacted only for the corresponding checks."
    )
    add_diagram(
        doc, "use_case.png", "Figure 6.4. Use case diagram for the current implementation.",
        "A registered user can use the account and security-tool functions. SMTP participates "
        "in OTP delivery; VirusTotal and XposedOrNot participate in their respective lookup "
        "use cases. The diagram does not imply features such as logout or scan-history reporting."
    )
    doc.add_page_break()
    add_diagram(
        doc, "system_architecture.png", "Figure 6.5. System architecture.",
        "The browser submits forms to Apache/PHP. PHP handlers use PDO for SQLite account "
        "queries, cURL for the VirusTotal API, PHP stream access for XposedOrNot and "
        "PHPMailer/SMTP for registration OTP delivery."
    )
    add_diagram(
        doc, "workflow.png", "Figure 6.6. Main account and tool workflow.",
        "Registration leads to OTP verification and then login. After login, the user can "
        "select a tool or visit the profile. The profile path is independent of the external "
        "lookup paths."
    )
    add_heading(doc, "6.3 Data Dictionary", 2)
    add_body(
        doc,
        "The data types and constraints below come from database/setup.php and the live "
        "SQLite schema. The setup script currently drops the users table before creating "
        "it; its destructive behavior is a maintenance risk and is not required for normal "
        "page requests."
    )
    add_table(doc, ["Table", "Field", "SQLite type", "Key / constraint", "Description"], [
        ("users", "id", "INTEGER", "Primary key; AUTOINCREMENT", "Internal unique account identifier."),
        ("users", "name", "TEXT", "NOT NULL", "Name entered during registration."),
        ("users", "email", "TEXT", "NOT NULL; UNIQUE", "Account email used for login and profile display."),
        ("users", "password_hash", "TEXT", "NOT NULL", "Password hash verified at login; not a plaintext password."),
    ], [0.68, 1.05, 0.85, 1.6, 2.37], 8.1)
    add_body(
        doc,
        "There is no foreign key because the database contains no second application "
        "table. OTP values, expiry times and pending registration data are kept in the "
        "PHP session during the verification flow and are not represented as a persisted "
        "database table in the inspected schema."
    )

    # CHAPTER 7 in landscape for the required seven-column test matrix.
    landscape = doc.add_section(WD_SECTION.NEW_PAGE)
    set_page(landscape, landscape=True)
    add_header_footer(landscape)
    add_heading(doc, "CHAPTER 7: TESTING", level=1)
    add_heading(doc, "Testing approach and evidence", 2)
    add_body(
        doc,
        "The local application pages were opened in a browser and the safe tool examples "
        "listed as executed were submitted to the running app. Registration email delivery, "
        "login with a real account, OTP acceptance/rejection and profile-changing actions "
        "were not executed. They are marked Proposed rather than reported as passing. "
        "Profile rendering used a temporary synthetic account and no account data was retained."
    )
    test_rows = [
        ("TC-01", "Registration", "Submit valid name, reserved email, matching test passwords.", "Synthetic valid form data.", "OTP email is sent and verification page opens.", "Not executed; would trigger configured SMTP. Source flow reviewed.", "Proposed"),
        ("TC-02", "Registration", "Use mismatched passwords or invalid email.", "Invalid email / different confirmation.", "Validation message; no account created.", "Not executed; validation branches reviewed in code.", "Proposed"),
        ("TC-03", "Login", "Submit valid existing account credentials.", "Valid account email and password.", "Password verifies; session begins; redirect to an allowed page.", "Not executed with a real account.", "Proposed"),
        ("TC-04", "Login", "Submit invalid email or password.", "Malformed email or incorrect password.", "Generic credential error; no authenticated session.", "Not executed; rejection paths reviewed in code.", "Proposed"),
        ("TC-05", "OTP", "Submit correct code before the five-minute expiry.", "Valid six-digit session OTP.", "Account row is inserted and pending OTP data is cleared.", "Not executed; no registration email was sent.", "Proposed"),
        ("TC-06", "OTP", "Submit an incorrect or expired code.", "Wrong six digits / expired session.", "Error is shown and account is not created.", "Not executed; mismatch/expiry branches reviewed.", "Proposed"),
        ("TC-07", "Profile", "Render profile with a temporary synthetic local session.", "Demo profile row; no real user data.", "Account details and profile forms render.", "Executed: page rendered; temporary row removed after capture.", "Pass"),
        ("TC-08", "Profile", "Change email/password with current password and valid data.", "Synthetic account and valid form data.", "Only requested field changes; success message appears.", "Not executed; no account-changing operation was performed.", "Proposed"),
        ("TC-09", "Profile", "Use an incorrect current password or mismatched new password.", "Invalid current password / confirmation.", "Update is rejected and existing account remains unchanged.", "Not executed; validation branches reviewed.", "Proposed"),
        ("TC-10", "Generator", "Generate using length 18 and all four character groups.", "Safe configuration; generated value hidden.", "A string of selected length is rendered.", "Executed: output generated; value redacted from screenshot/report.", "Pass"),
        ("TC-11", "Strength checker", "Check a weak demonstration input.", "Non-sensitive weak sample; value hidden.", "Weak label and failed rules are displayed.", "Executed: Weak result rendered.", "Pass"),
        ("TC-12", "Strength checker", "Check a strong demonstration input.", "Non-sensitive test string; value hidden.", "Strong label and all five rules pass.", "Executed: Strong result rendered.", "Pass"),
        ("TC-13", "File checker", "Upload a small harmless text sample and query its hash.", "Locally created safe demo text file.", "SHA-256 is calculated; matching report is shown if available.", "Executed: hash calculated; service returned no existing report.", "Pass*"),
        ("TC-14", "File checker", "Submit an invalid/empty hash or upload error.", "Malformed hash / no valid file.", "Input error or clear no-result response; no unsafe claim.", "Not executed; error paths were not validated end to end.", "Proposed"),
        ("TC-15", "Email breach checker", "Check a reserved example address.", "security-demo@example.com.", "A valid service response is rendered without exposing private data.", "Executed: XposedOrNot returned no known records for this example.", "Pass"),
        ("TC-16", "Email breach checker", "Submit an invalid email address.", "Invalid email format.", "Validation error; external request is not made.", "Not executed; validation path reviewed in source.", "Proposed"),
    ]
    add_table(doc,
              ["Test Case ID", "Feature", "Test Description", "Input", "Expected Result", "Actual Result", "Status"],
              test_rows, [0.62, 1.0, 1.8, 1.4, 1.75, 2.35, 0.75], 7.6)
    add_body(
        doc,
        "*Pass means the upload/hash workflow executed and returned the expected no-existing-report "
        "message for this safe sample. It does not mean VirusTotal identified the file as harmless. "
        "A “Proposed” case is not represented as executed or passed.",
        italic=True, after=4
    )

    # Return to portrait for screenshot chapter.
    portrait = doc.add_section(WD_SECTION.NEW_PAGE)
    set_page(portrait, landscape=False)
    add_header_footer(portrait)
    add_heading(doc, "CHAPTER 8: SCREENSHOTS OF PROJECT", level=1)
    add_body(
        doc,
        "All figures below are unaltered application screenshots except that test password "
        "values were redacted for privacy. Forms and results were captured from the local "
        "XAMPP application at 1600 × 900. Screenshots showing profile details use a temporary "
        "synthetic demo account that was removed after capture. The default route is the "
        "Password Generator; no separate dashboard page was found."
    )
    screenshot_figures = [
        ("home-dashboard.png", "Figure 8.1. Home page / default landing view.",
         "The root route opens the Password Generator and shared navigation. This is the closest implemented equivalent to a home dashboard; a separate dashboard component was not found."),
        ("registration.png", "Figure 8.2. User registration page.",
         "The form collects name, email, password and password confirmation. The screenshot contains no entered account data."),
        ("login.png", "Figure 8.3. Login page.",
         "The login form accepts an email address and password. Authentication is handled by the PHP login handler."),
        ("otp-verification.png", "Figure 8.4. OTP verification page.",
         "The page asks for a six-digit code. No actual OTP was generated or displayed in this screenshot."),
        ("user-profile.png", "Figure 8.5. User profile details and email form.",
         "Shows account details and the email-change interface populated with synthetic demo data only."),
        ("user-profile-actions.png", "Figure 8.6. Profile password and deletion actions.",
         "Shows the password-change form and account-deletion action. No change or deletion was submitted."),
        ("password-generator-options.png", "Figure 8.7. Password Generator options.",
         "Shows a safe configuration state with a selected length and character groups, before submission."),
        ("password-generator-output.png", "Figure 8.8. Password Generator result.",
         "The generated result was produced by the app. Its value has been hidden; the configured length and character groups remain visible."),
        ("strength-weak.png", "Figure 8.9. Password Strength Checker — weak result.",
         "The app renders a Weak result and identifies which basic rules fail. The test input is hidden."),
        ("strength-strong.png", "Figure 8.10. Password Strength Checker — strong result.",
         "The app renders a Strong result with all five checks passing. The test input is hidden."),
        ("file-checker-form.png", "Figure 8.11. File Security Checker form.",
         "Shows the file-upload option and a separate SHA-256 hash lookup option."),
        ("file-checker-result.png", "Figure 8.12. File Security Checker sample result.",
         "A locally created harmless text file was hashed. The live lookup returned no existing VirusTotal report for that hash; this is not a clean verdict."),
        ("email-breach-checker.png", "Figure 8.13. Email Breach Checker form.",
         "Shows the email-address input before a request is submitted."),
        ("email-breach-result.png", "Figure 8.14. Email Breach Checker result.",
         "For the reserved example address used in testing, the service returned no known breach records. This single result is not a general security guarantee."),
    ]
    for index, (filename, caption, explanation) in enumerate(screenshot_figures):
        if index % 2 == 0:
            if index:
                doc.add_page_break()
            add_heading(doc, f"Application evidence {index + 1:02d}–{min(index + 2, len(screenshot_figures)):02d}", 2)
        path = SCREENSHOT_DIR / filename
        if not path.exists():
            raise FileNotFoundError(f"Required genuine screenshot is missing: {path}")
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(0)
        p.add_run().add_picture(str(path), width=Inches(6.55))
        add_caption(doc, caption)
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_after = Pt(7)
        r = p.add_run(explanation)
        set_run_font(r, 9.5, color=MUTED)

    # CHAPTER 9
    add_chapter(doc, 9, "Future Scope and Further Enhancement of the Project")
    add_body(
        doc,
        "The following items are proposals, not features found in the current application. "
        "They should be prioritized according to project goals, service terms and user consent."
    )
    add_table(doc, ["Proposed improvement", "Reason / possible outcome", "Current status"], [
        ("Dedicated dashboard", "Show module links, recent activity and clear service status.", "Not implemented; default route is the generator."),
        ("Optional scan history", "Let a user review previous checks with explicit retention controls.", "No history table was found."),
        ("Richer file report", "Show timestamps, report links and robust service errors when returned.", "Current code retrieves a report by hash and renders selected fields."),
        ("New-file scanning option", "If supported and approved, add a separate upload flow with size/type controls and clear consent.", "Current implementation does not upload content to VirusTotal."),
        ("Improved password guidance", "Use safer input handling and a broader, explainable assessment.", "Current checker uses five composition rules only."),
        ("Security hardening", "Move credentials to environment configuration; apply CSRF protection and rate limits consistently.", "Recommended; not uniformly implemented."),
        ("Operational resilience", "Add timeouts, structured service errors, backups and database migrations.", "Not found in the reviewed implementation."),
        ("Additional integrations", "Evaluate other reputable services after reviewing privacy, API terms and data minimization.", "Proposed only; no additional API integration found."),
    ], [1.55, 3.65, 1.9], 8.5)
    add_body(
        doc,
        "A future implementation should avoid implying that a missing report means a file "
        "is safe or that no breach exists anywhere. Results should be described as responses "
        "from the selected service at the time of the request."
    )

    # CHAPTER 10
    add_chapter(doc, 10, "Conclusion")
    add_body(
        doc,
        "Total Security delivers a compact set of account and security-tool features in a "
        "PHP application hosted by XAMPP. The inspected source implements user registration, "
        "email OTP verification, login, profile viewing and account actions; it also implements "
        "password generation, a rule-based strength check, a VirusTotal file-hash report lookup "
        "and an XposedOrNot email-breach lookup."
    )
    add_body(
        doc,
        "The project uses HTML and CSS for its server-rendered interface, PHP for request "
        "handling, SQLite through PDO for account data, PHPMailer for OTP email, and external "
        "services for the two lookups. The database schema is deliberately small: one users "
        "table with an id, name, unique email and password hash. The running examples verified "
        "that the generator produced an output, the strength checker returned both Weak and "
        "Strong outcomes, and the two external checks returned their observed sample responses."
    )
    add_body(
        doc,
        "As a college project, the system demonstrates how web forms, sessions, password "
        "hashes, prepared database statements and APIs can be combined in a single workflow. "
        "It achieves its educational objectives by making these functions visible and "
        "testable while also exposing realistic limits: external dependencies, a simple "
        "password heuristic, lookup-only file checking and unfinished production hardening."
    )
    add_heading(doc, "Learning outcomes demonstrated", 2)
    add_bullet_list(doc, [
        "Connecting browser forms to PHP request handlers and server-rendered responses.",
        "Designing a small SQLite schema and using prepared queries for account operations.",
        "Applying password hashing, session handling, input checks and selected CSRF protections.",
        "Calling third-party services and presenting their responses without overstating what they prove.",
        "Planning tests that separate executed evidence from proposed coverage."
    ])

    # References / source basis
    doc.add_page_break()
    add_heading(doc, "REFERENCES AND SOURCE BASIS", level=1)
    add_body(doc, "The project-specific facts in this report were checked against the following local files and schema:")
    add_bullet_list(doc, [
        "client/index.php — page routing, session checks and page inclusion.",
        "client/components/register_handler.php, login_handler.php, verify_otp_handler.php, profile_handler.php and send_otp.php — account and OTP behavior.",
        "client/pages/generator.php, strength.php, filechecker.php and emailchecker.php — tool inputs and result rendering.",
        "database/db.php and database/setup.php — SQLite connection and users table definition.",
        "config/virustotal.php and config/xposedornot.php — external service endpoints (secret values intentionally omitted).",
        "PHPMailer-master/VERSION and the bundled PHPMailer source — mail-library identification.",
        "database/security.db — schema metadata only; no account records are reproduced."
    ], size=11)
    add_heading(doc, "External technical references", 2)
    add_bullet_list(doc, [
        "PHP Manual, password_hash(): https://www.php.net/manual/en/function.password-hash.php",
        "PHP Manual, password_verify(): https://www.php.net/manual/en/function.password-verify.php",
        "PHP Manual, random_int(): https://www.php.net/manual/en/function.random-int.php",
        "SQLite documentation: https://www.sqlite.org/docs.html",
        "VirusTotal API v3 file information: https://docs.virustotal.com/reference/file-info",
        "XposedOrNot email-check endpoint observed in project source: https://api.xposedornot.com/v1/check-email/{email}",
        "PHPMailer project: https://github.com/PHPMailer/PHPMailer"
    ], size=11)
    add_body(
        doc,
        "Review date: 6 December 2026. Runtime versions reported are local environment "
        "observations, not a complete deployment specification. Service policies and API "
        "behavior can change; consult their current documentation before deployment.",
        italic=True
    )

    doc.save(DOCX_PATH)
    subprocess.run(
        [
            "powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass",
            "-File", str(ROOT / "export_word_report.ps1"),
            str(DOCX_PATH), str(PDF_PATH),
        ],
        check=True,
    )
    return DOCX_PATH


if __name__ == "__main__":
    print(build_report())
