from pathlib import Path
import subprocess

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt


ROOT = Path(__file__).resolve().parent
SCREENSHOTS = ROOT / "screenshots"
OUTPUT = ROOT / "Total_Security_Project_Presentation.pptx"

SW, SH = 13.333, 7.5
BG = "0A1020"
PANEL = "111C31"
PANEL_2 = "162541"
CYAN = "43D9F2"
BLUE = "78A7FF"
WHITE = "F4F7FF"
MUTED = "A8B6D2"
GREEN = "55D6A0"
AMBER = "FFC96B"
RED = "FF7889"
LINE = "283858"
FONT = "Aptos"


def rgb(value):
    return RGBColor.from_string(value)


def add_box(slide, x, y, w, h, color=PANEL, radius=True, line=LINE, transparency=0):
    kind = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = rgb(color)
    shape.fill.transparency = transparency
    shape.line.color.rgb = rgb(line)
    shape.line.width = Pt(0.7)
    return shape


def add_text(slide, x, y, w, h, text, size=16, color=WHITE, bold=False,
             font=FONT, align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, margin=0):
    shape = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = shape.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.margin_left = Inches(margin)
    frame.margin_right = Inches(margin)
    frame.margin_top = Inches(margin)
    frame.margin_bottom = Inches(margin)
    frame.vertical_anchor = valign
    paragraph = frame.paragraphs[0]
    paragraph.alignment = align
    paragraph.space_after = Pt(0)
    run = paragraph.add_run()
    run.text = text
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = rgb(color)
    return shape


def add_bg(slide, page, section=None, title=None):
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = rgb(BG)
    for x, y, size, color, alpha in [
        (10.4, -1.6, 4.2, "122B4B", 25),
        (-1.9, 5.9, 3.0, "10223D", 32),
        (11.5, 5.7, 1.4, "0E4560", 55),
    ]:
        orb = slide.shapes.add_shape(
            MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(size), Inches(size)
        )
        orb.fill.solid()
        orb.fill.fore_color.rgb = rgb(color)
        orb.fill.transparency = alpha
        orb.line.fill.background()
    if page > 1:
        add_box(slide, 0.68, 0.42, 0.08, 0.48, CYAN, radius=False, line=CYAN)
        add_text(slide, 0.92, 0.27, 8.6, 0.18, section or "TOTAL SECURITY",
                 size=8.5, color=CYAN, bold=True)
        title_shape = add_text(slide, 0.92, 0.5, 10.8, 0.48, title or "TOTAL SECURITY",
                               size=24, color=WHITE, bold=True)
        add_text(slide, 12.05, 0.51, 0.62, 0.27, f"{page:02d}",
                 size=11, color=CYAN, bold=True, align=PP_ALIGN.RIGHT)
        line = slide.shapes.add_connector(
            MSO_CONNECTOR.STRAIGHT, Inches(0.72), Inches(1.13),
            Inches(12.62), Inches(1.13)
        )
        line.line.color.rgb = rgb(LINE)
        line.line.width = Pt(0.8)
        add_text(slide, 0.72, 7.13, 9.5, 0.18,
                 "TOTAL SECURITY  /  BCA PROJECT PRESENTATION",
                 size=8, color=MUTED)
        add_text(slide, 12.05, 7.11, 0.58, 0.2, f"{page:02d}",
                 size=9, color=MUTED, align=PP_ALIGN.RIGHT)
        return title_shape


def add_caption(slide, x, y, w, text):
    add_text(slide, x, y, w, 0.24, text.upper(), size=9, color=CYAN, bold=True)


def add_bullet(slide, x, y, w, text, size=14, color=WHITE, accent=CYAN, h=0.56):
    dot = slide.shapes.add_shape(
        MSO_SHAPE.OVAL, Inches(x), Inches(y + 0.1), Inches(0.09), Inches(0.09)
    )
    dot.fill.solid()
    dot.fill.fore_color.rgb = rgb(accent)
    dot.line.fill.background()
    add_text(slide, x + 0.22, y, w - 0.22, h, text, size=size, color=color)


def add_image(slide, name, x, y, w, h):
    path = SCREENSHOTS / name
    if not path.exists():
        raise FileNotFoundError(f"Required genuine app screenshot is missing: {path}")
    pic = slide.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(w), Inches(h))
    frame = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h)
    )
    frame.fill.background()
    frame.line.color.rgb = rgb("395273")
    frame.line.width = Pt(1.0)
    return pic


def add_card(slide, x, y, w, h, title, body, number=None, accent=CYAN):
    add_box(slide, x, y, w, h, color=PANEL)
    if number is not None:
        badge = slide.shapes.add_shape(
            MSO_SHAPE.OVAL, Inches(x + 0.22), Inches(y + 0.22),
            Inches(0.42), Inches(0.42)
        )
        badge.fill.solid()
        badge.fill.fore_color.rgb = rgb("173550")
        badge.line.color.rgb = rgb(accent)
        add_text(slide, x + 0.22, y + 0.29, 0.42, 0.18, str(number),
                 size=10, color=accent, bold=True, align=PP_ALIGN.CENTER)
        tx, ty, tw = x + 0.78, y + 0.23, w - 1.0
    else:
        tx, ty, tw = x + 0.24, y + 0.22, w - 0.48
    add_text(slide, tx, ty, tw, 0.36, title, size=15, color=WHITE, bold=True)
    add_text(slide, x + 0.24, y + 0.76, w - 0.48, h - 0.9,
             body, size=12, color=MUTED)


def add_arrow(slide, x, y, w=0.38, h=0.2, direction="right"):
    kind = {
        "right": MSO_SHAPE.RIGHT_ARROW,
        "down": MSO_SHAPE.DOWN_ARROW,
        "left": MSO_SHAPE.LEFT_ARROW,
    }[direction]
    arrow = slide.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    arrow.fill.solid()
    arrow.fill.fore_color.rgb = rgb(CYAN)
    arrow.line.fill.background()
    return arrow


def mark_animation_target(slide, title_shape):
    title_shape._element.nvSpPr.cNvPr.set("name", "SlideTitle")


def new_slide(prs, page, title, eyebrow=None):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    title_shape = add_bg(slide, page, eyebrow or "TOTAL SECURITY", title)
    mark_animation_target(slide, title_shape)
    return slide, title_shape


def add_cover(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_bg(slide, 1)
    add_text(slide, 0.92, 0.68, 5.5, 0.35, "BCA PROJECT  /  CYBERSECURITY",
             size=11, color=CYAN, bold=True)
    cover_title = add_text(slide, 0.88, 1.55, 6.4, 1.8, "TOTAL\nSECURITY",
                           size=42, color=WHITE, bold=True)
    mark_animation_target(slide, cover_title)
    add_text(slide, 0.94, 3.62, 5.7, 0.78,
             "A practical web platform for password hygiene and exposure checks.",
             size=19, color=MUTED)
    for i, label in enumerate(["ACCOUNT ACCESS", "PASSWORD TOOLS", "EXPOSURE CHECKS"]):
        x = 0.94 + i * 1.78
        add_box(slide, x, 4.78, 1.65, 0.38, PANEL_2, line="35516C")
        add_text(slide, x + 0.06, 4.89, 1.53, 0.14, label, size=7.5,
                 color=CYAN, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, 0.94, 5.63, 5.6, 0.32, "Presented by  [Student Name]",
             size=15, color=WHITE, bold=True)
    add_text(slide, 0.94, 6.03, 6.5, 0.27,
             "[College Name]  |  BCA Third Year  |  [Academic Year]",
             size=11, color=MUTED)

    center_x, center_y = 9.75, 3.55
    for size, color, alpha in [(3.7, "183658", 18), (2.8, "15334D", 6), (1.8, "112B47", 0)]:
        circle = slide.shapes.add_shape(
            MSO_SHAPE.OVAL, Inches(center_x - size / 2), Inches(center_y - size / 2),
            Inches(size), Inches(size)
        )
        circle.fill.solid()
        circle.fill.fore_color.rgb = rgb(color)
        circle.fill.transparency = alpha
        circle.line.color.rgb = rgb("285577")
        circle.line.width = Pt(1.2)
    shield = slide.shapes.add_shape(
        MSO_SHAPE.PENTAGON, Inches(9.08), Inches(2.76), Inches(1.35), Inches(1.5)
    )
    shield.rotation = 180
    shield.fill.solid()
    shield.fill.fore_color.rgb = rgb("123F5A")
    shield.line.color.rgb = rgb(CYAN)
    shield.line.width = Pt(2)
    add_text(slide, 9.2, 3.26, 1.1, 0.45, "TS", size=28,
             color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, 8.0, 5.8, 3.8, 0.3, "SECURE  •  SIMPLE  •  CONNECTED",
             size=10, color=CYAN, bold=True, align=PP_ALIGN.CENTER)


def build_deck():
    prs = Presentation()
    prs.slide_width = Inches(SW)
    prs.slide_height = Inches(SH)
    prs.core_properties.title = "Total Security — BCA Project Presentation"
    prs.core_properties.subject = "Verified project features, architecture, and limitations"
    prs.core_properties.author = "[Student Name]"
    prs.core_properties.keywords = "Total Security, PHP, SQLite, BCA, cybersecurity"

    add_cover(prs)

    slide, anim = new_slide(prs, 2, "Project snapshot", "01  /  INTRODUCTION")
    add_image(slide, "home-dashboard.png", 0.72, 1.55, 7.12, 4.0)
    add_caption(slide, 0.76, 5.68, 6.9, "Actual app home screen — default module")
    add_box(slide, 8.18, 1.55, 4.45, 4.92)
    add_text(slide, 8.52, 1.9, 3.75, 0.5, "What is Total Security?", 20, WHITE, True)
    add_text(slide, 8.52, 2.52, 3.72, 1.0,
             "A PHP web app that brings account access, password utilities and two exposure lookups into one interface.",
             15, MUTED)
    add_bullet(slide, 8.52, 3.8, 3.65, "Built for a local XAMPP environment", 13)
    add_bullet(slide, 8.52, 4.48, 3.65, "Uses a local SQLite user store", 13)
    add_bullet(slide, 8.52, 5.16, 3.65, "Connects to external security services", 13)
    add_text(slide, 8.52, 6.0, 3.7, 0.35,
             "One interface; focused, practical checks.", 12, CYAN, True)
    mark_animation_target(slide, anim)

    slide, anim = new_slide(prs, 3, "Objectives & project scope", "02  /  PROJECT GOALS")
    add_text(slide, 0.8, 1.45, 8.5, 0.45,
             "The project combines everyday account protection with simple security checks.",
             16, MUTED)
    cards = [
        ("Protect access", "Create accounts, verify email, authenticate users and manage profile details."),
        ("Improve password habits", "Generate random strings and explain five basic strength checks."),
        ("Check file reputation", "Look up a SHA-256 file hash in VirusTotal's existing file reports."),
        ("Check breach exposure", "Ask XposedOrNot whether an email appears in its breach data."),
    ]
    positions = [(0.8, 2.15), (6.85, 2.15), (0.8, 4.35), (6.85, 4.35)]
    for i, ((title, body), (x, y)) in enumerate(zip(cards, positions), 1):
        add_card(slide, x, y, 5.65, 1.75, title, body, number=f"{i:02d}")
    mark_animation_target(slide, anim)

    slide, anim = new_slide(prs, 4, "Technology stack", "03  /  IMPLEMENTATION")
    stack = [
        ("PHP", "Server-side routing, validation and feature logic", "SERVER"),
        ("HTML", "Forms, labels and server-rendered page structure", "CLIENT"),
        ("CSS", "Responsive dark theme and page-specific styling", "CLIENT"),
        ("SQLite + PDO", "Local user table and parameterized queries", "DATA"),
        ("XAMPP / Apache", "Local web server and PHP runtime", "RUNTIME"),
        ("Integrations", "PHPMailer, VirusTotal v3 and XposedOrNot", "SERVICES"),
    ]
    for i, (name, body, tag) in enumerate(stack):
        col, row = i % 3, i // 3
        x, y = 0.8 + col * 4.12, 1.65 + row * 2.25
        add_box(slide, x, y, 3.78, 1.82)
        add_text(slide, x + 0.24, y + 0.22, 3.25, 0.22, tag, 9, CYAN, True)
        add_text(slide, x + 0.24, y + 0.57, 3.25, 0.36, name, 19, WHITE, True)
        add_text(slide, x + 0.24, y + 1.04, 3.25, 0.58, body, 12, MUTED)
    add_text(slide, 0.85, 6.42, 11.6, 0.32,
             "Source inspection found no standalone JavaScript files; JavaScript is limited to a browser-side delete confirmation.",
             11, MUTED)
    mark_animation_target(slide, anim)

    slide, anim = new_slide(prs, 5, "System architecture", "04  /  REQUEST FLOW")
    nodes = [
        (0.82, 2.18, 2.55, 1.28, "WEB BROWSER", "HTML forms + CSS"),
        (4.62, 2.18, 3.25, 1.28, "PHP APPLICATION", "Apache / XAMPP"),
        (10.0, 2.18, 2.52, 1.28, "SQLITE", "users table"),
        (3.3, 4.65, 3.25, 1.35, "VIRUSTOTAL", "SHA-256 report lookup"),
        (7.02, 4.65, 2.62, 1.35, "XPOSEDORNOT", "Email breach lookup"),
        (10.1, 4.65, 2.42, 1.35, "SMTP / PHPMailer", "OTP delivery"),
    ]
    for x, y, w, h, title, body in nodes:
        add_box(slide, x, y, w, h, color=PANEL_2, line="365574")
        add_text(slide, x + 0.16, y + 0.25, w - 0.32, 0.28, title,
                 13, CYAN, True, align=PP_ALIGN.CENTER)
        add_text(slide, x + 0.14, y + 0.69, w - 0.28, 0.28, body,
                 11, MUTED, align=PP_ALIGN.CENTER)
    add_arrow(slide, 3.64, 2.7, 0.55, 0.23)
    add_arrow(slide, 8.48, 2.7, 0.55, 0.23)
    add_arrow(slide, 5.48, 3.72, 0.25, 0.52, direction="down")
    add_arrow(slide, 7.96, 3.72, 0.25, 0.52, direction="down")
    add_arrow(slide, 10.96, 3.72, 0.25, 0.52, direction="down")
    add_text(slide, 0.92, 5.05, 2.0, 0.8,
             "PHP validates requests, reads and writes user data, and renders results back to the browser.",
             12, MUTED)
    add_text(slide, 0.92, 6.1, 11.1, 0.34,
             "External checks use a file hash or email address; uploaded file contents are not sent to VirusTotal by this implementation.",
             11, AMBER, True)
    mark_animation_target(slide, anim)

    slide, anim = new_slide(prs, 6, "Registration & login", "05  /  ACCOUNT ACCESS")
    add_text(slide, 0.82, 1.42, 5.7, 0.42,
             "Registration validates inputs and stores a password hash after OTP verification.",
             13, MUTED)
    add_text(slide, 6.84, 1.42, 5.65, 0.42,
             "Login checks the submitted password against the stored hash.",
             13, MUTED)
    add_image(slide, "registration.png", 0.8, 1.98, 5.78, 3.25)
    add_image(slide, "login.png", 6.76, 1.98, 5.78, 3.25)
    add_caption(slide, 0.84, 5.36, 5.6, "Create account — real app screen")
    add_caption(slide, 6.8, 5.36, 5.6, "Login — real app screen")
    add_bullet(slide, 0.86, 5.82, 5.55, "Prepared SQL and duplicate-email check", 12, h=0.4)
    add_bullet(slide, 6.82, 5.82, 5.6, "password_verify + session ID regeneration", 12, h=0.4)
    mark_animation_target(slide, anim)

    slide, anim = new_slide(prs, 7, "Email OTP verification", "06  /  ACCOUNT ACCESS")
    add_image(slide, "otp-verification.png", 0.8, 1.7, 6.1, 3.43)
    add_caption(slide, 0.84, 5.28, 5.9, "Actual OTP entry page")
    add_text(slide, 7.35, 1.72, 4.95, 0.4, "How the flow works", 20, WHITE, True)
    otp_steps = [
        "A six-digit OTP is generated on the server.",
        "Registration details and the OTP are held in the PHP session.",
        "The OTP expires after five minutes.",
        "A match creates the account; a mismatch or expiry shows an error.",
    ]
    for i, text in enumerate(otp_steps):
        add_bullet(slide, 7.4, 2.35 + i * 0.78, 4.85, text, 13, h=0.66)
    add_box(slide, 7.35, 5.75, 4.95, 0.66, color="142B3A", line="276274")
    add_text(slide, 7.57, 5.91, 4.5, 0.32,
             "Email is sent through PHPMailer over SMTP with STARTTLS.",
             11, CYAN)
    mark_animation_target(slide, anim)

    slide, anim = new_slide(prs, 8, "User profile management", "07  /  ACCOUNT ACCESS")
    add_image(slide, "user-profile.png", 0.78, 1.58, 5.82, 3.28)
    add_image(slide, "user-profile-actions.png", 6.76, 1.58, 5.82, 3.28)
    add_caption(slide, 0.82, 4.98, 5.7, "Account details and email update")
    add_caption(slide, 6.8, 4.98, 5.7, "Password update and account deletion")
    add_bullet(slide, 0.84, 5.48, 11.5,
               "Change email or password; current password is checked before either change.", 13, h=0.47)
    add_bullet(slide, 0.84, 6.05, 11.5,
               "Profile forms use a CSRF token; account deletion requires a browser confirmation.", 13, h=0.47)
    add_text(slide, 0.84, 6.58, 11.2, 0.25,
             "Screenshots use a temporary synthetic demo account; its database row was removed after capture.",
             9, MUTED)
    mark_animation_target(slide, anim)

    slide, anim = new_slide(prs, 9, "Password generator", "08  /  PASSWORD TOOLS")
    add_image(slide, "password-generator-output.png", 0.78, 1.65, 7.25, 4.08)
    add_caption(slide, 0.82, 5.86, 7.0, "Actual generated result — value hidden")
    add_text(slide, 8.45, 1.75, 3.9, 0.42, "Choose the recipe", 20, WHITE, True)
    add_bullet(slide, 8.48, 2.43, 3.7, "Set a length and select character groups.", 13, h=0.72)
    add_bullet(slide, 8.48, 3.32, 3.7, "PHP selects characters using random_int().", 13, h=0.72)
    add_bullet(slide, 8.48, 4.21, 3.7, "The result is displayed in a read-only field.", 13, h=0.72)
    add_box(slide, 8.43, 5.25, 3.98, 0.78, color="142B3A", line="276274")
    add_text(slide, 8.66, 5.45, 3.55, 0.38,
             "Password output intentionally redacted in the screenshot.",
             11, CYAN)
    mark_animation_target(slide, anim)

    slide, anim = new_slide(prs, 10, "Password strength checker", "09  /  PASSWORD TOOLS")
    add_image(slide, "strength-weak.png", 0.75, 1.55, 5.86, 3.3)
    add_image(slide, "strength-strong.png", 6.73, 1.55, 5.86, 3.3)
    add_caption(slide, 0.79, 4.96, 5.7, "Weak example result")
    add_caption(slide, 6.77, 4.96, 5.7, "Strong example result")
    add_box(slide, 0.78, 5.38, 11.8, 1.18)
    add_text(slide, 1.03, 5.59, 2.2, 0.3, "5 SIMPLE CHECKS", 11, CYAN, True)
    add_text(slide, 3.0, 5.55, 9.1, 0.36,
             "8+ characters  ·  uppercase  ·  lowercase  ·  number  ·  symbol",
             13, WHITE)
    add_text(slide, 1.03, 6.07, 10.9, 0.32,
             "Each rule adds one point: 0–2 Weak, 3–4 Medium, 5 Strong. This is a basic rule check, not a breach or entropy test.",
             11, MUTED)
    mark_animation_target(slide, anim)

    slide, anim = new_slide(prs, 11, "File security checker", "10  /  EXTERNAL LOOKUP")
    add_image(slide, "file-checker-form.png", 0.77, 1.48, 5.86, 3.3)
    add_image(slide, "file-checker-result.png", 6.73, 1.48, 5.86, 3.3)
    add_caption(slide, 0.81, 4.89, 5.7, "Upload or enter a SHA-256 hash")
    add_caption(slide, 6.77, 4.89, 5.7, "Actual sample lookup result")
    add_box(slide, 0.79, 5.3, 11.8, 1.27)
    add_bullet(slide, 1.04, 5.51, 11.15,
               "The app hashes an uploaded file locally, then requests VirusTotal's existing report by hash.", 12, h=0.38)
    add_bullet(slide, 1.04, 5.99, 11.15,
               "This sample hash had no report. A new hash is not submitted for scanning by this code.", 12, accent=AMBER, h=0.38)
    mark_animation_target(slide, anim)

    slide, anim = new_slide(prs, 12, "Email breach checker", "11  /  EXTERNAL LOOKUP")
    add_image(slide, "email-breach-result.png", 0.77, 1.62, 7.32, 4.12)
    add_caption(slide, 0.81, 5.88, 7.0, "Actual response for a reserved example address")
    add_text(slide, 8.52, 1.83, 3.8, 0.46, "XposedOrNot API", 20, WHITE, True)
    add_bullet(slide, 8.55, 2.53, 3.65, "Accepts a valid email address.", 13, h=0.62)
    add_bullet(slide, 8.55, 3.31, 3.65, "The server calls the email-check endpoint.", 13, h=0.62)
    add_bullet(slide, 8.55, 4.09, 3.65, "Returned breach names are listed; up to ten are displayed.", 13, h=0.76)
    add_box(slide, 8.5, 5.05, 3.86, 0.95, color="142B3A", line="276274")
    add_text(slide, 8.72, 5.27, 3.4, 0.54,
             "Example result: no records returned for security-demo@example.com.",
             11, CYAN)
    mark_animation_target(slide, anim)

    slide, anim = new_slide(prs, 13, "Database & security controls", "12  /  DATA AND SECURITY")
    add_box(slide, 0.8, 1.55, 4.1, 4.92)
    add_text(slide, 1.1, 1.85, 3.45, 0.4, "SQLite  /  users", 18, WHITE, True)
    fields = [
        ("id", "INTEGER · primary key"),
        ("name", "TEXT · required"),
        ("email", "TEXT · required · unique"),
        ("password_hash", "TEXT · required"),
    ]
    for i, (field, detail) in enumerate(fields):
        y = 2.55 + i * 0.72
        add_box(slide, 1.08, y, 3.5, 0.54, color=PANEL_2, line="263C5B")
        add_text(slide, 1.26, y + 0.14, 1.28, 0.22, field, 12, CYAN, True)
        add_text(slide, 2.56, y + 0.14, 1.82, 0.22, detail, 10, MUTED)
    add_text(slide, 1.08, 5.65, 3.45, 0.48,
             "One account table; no tool history table found.",
             11, MUTED)
    controls = [
        ("Password storage", "password_hash() and password_verify()"),
        ("Database access", "PDO prepared statements for account queries"),
        ("Request protection", "CSRF checks on registration and profile forms"),
        ("Session handling", "Login regenerates the session ID"),
        ("OTP flow", "random_int() code with five-minute expiry"),
        ("Output handling", "Account-facing names and emails are HTML-escaped"),
    ]
    for i, (title, body) in enumerate(controls):
        col, row = i % 2, i // 2
        x, y = 5.25 + col * 3.68, 1.58 + row * 1.54
        add_box(slide, x, y, 3.36, 1.25)
        add_text(slide, x + 0.2, y + 0.2, 2.95, 0.27, title, 13, CYAN, True)
        add_text(slide, x + 0.2, y + 0.58, 2.95, 0.45, body, 10.5, MUTED)
    mark_animation_target(slide, anim)

    slide, anim = new_slide(prs, 14, "End-to-end user workflow", "13  /  SYSTEM WORKFLOW")
    flow = [
        ("01", "Register", "Name, email,\npassword"),
        ("02", "Verify", "Enter email\nOTP"),
        ("03", "Login", "Validated\nsession"),
        ("04", "Choose tool", "Password or\nexposure check"),
        ("05", "View result", "Rule score or\nAPI response"),
    ]
    xs = [0.78, 3.25, 5.72, 8.19, 10.66]
    for i, (num, title, body) in enumerate(flow):
        add_box(slide, xs[i], 2.15, 1.92, 1.72, color=PANEL_2, line="365574")
        add_text(slide, xs[i] + 0.18, 2.38, 0.5, 0.22, num, 11, CYAN, True)
        add_text(slide, xs[i] + 0.18, 2.78, 1.58, 0.32, title, 14, WHITE, True)
        add_text(slide, xs[i] + 0.18, 3.2, 1.58, 0.48, body, 10.5, MUTED)
        if i < len(flow) - 1:
            add_arrow(slide, xs[i] + 2.04, 2.88, 0.32, 0.18)
    add_box(slide, 3.25, 4.78, 6.45, 0.9, color="142B3A", line="276274")
    add_text(slide, 3.55, 5.04, 5.85, 0.32,
             "Profile path: view details  →  change email/password  →  optional account deletion",
             12, CYAN, True, align=PP_ALIGN.CENTER)
    add_text(slide, 1.35, 6.12, 10.65, 0.36,
             "The PHP app guards account and tool actions with a logged-in session; external lookups happen server-side.",
             12, MUTED, align=PP_ALIGN.CENTER)
    mark_animation_target(slide, anim)

    slide, anim = new_slide(prs, 15, "Limitations & next improvements", "14  /  ROADMAP")
    add_box(slide, 0.8, 1.62, 5.76, 4.95)
    add_box(slide, 6.78, 1.62, 5.76, 4.95, color="102334", line="276274")
    add_text(slide, 1.12, 1.94, 5.1, 0.42, "Current limitations", 19, WHITE, True)
    add_text(slide, 7.1, 1.94, 5.0, 0.42, "Practical improvements", 19, CYAN, True)
    limitations = [
        "The strength checker scores five simple rules only.",
        "A new file hash has no VirusTotal report to retrieve.",
        "The database stores users only; no scan history or audit log.",
        "Mail and external checks need network access and valid service configuration.",
        "Some POST flows need broader CSRF and abuse protections.",
    ]
    improvements = [
        "Move API and mail credentials to protected environment settings.",
        "Add CSRF protection and rate limits across all sensitive actions.",
        "Add optional scan history with clear retention and consent.",
        "Improve password feedback with safer handling and richer guidance.",
        "Add deployment TLS, backups and clear service error handling.",
    ]
    for i, text in enumerate(limitations):
        add_bullet(slide, 1.14, 2.58 + i * 0.7, 5.0, text, 11.5, accent=AMBER, h=0.58)
    for i, text in enumerate(improvements):
        add_bullet(slide, 7.12, 2.58 + i * 0.7, 5.0, text, 11.5, accent=CYAN, h=0.58)
    mark_animation_target(slide, anim)

    slide, anim = new_slide(prs, 16, "Conclusion", "15  /  THANK YOU")
    add_text(slide, 0.92, 1.7, 6.2, 0.74,
             "A focused security toolkit,\nbuilt as a working PHP web project.",
             25, WHITE, True)
    add_bullet(slide, 0.96, 3.0, 5.95, "Combines registration, OTP and profile management.", 14, h=0.58)
    add_bullet(slide, 0.96, 3.8, 5.95, "Adds password generation and rule-based strength feedback.", 14, h=0.58)
    add_bullet(slide, 0.96, 4.6, 5.95, "Connects to external file-hash and email-breach lookups.", 14, h=0.58)
    add_text(slide, 0.96, 5.65, 5.95, 0.34,
             "[Student Name]  ·  [College Name]  ·  BCA Third Year",
             12, MUTED)
    add_box(slide, 8.0, 2.05, 4.15, 2.85, color=PANEL_2, line="365574")
    add_text(slide, 8.35, 2.72, 3.45, 0.7, "Thank you", 30, CYAN, True,
             align=PP_ALIGN.CENTER)
    add_text(slide, 8.35, 3.58, 3.45, 0.4, "Questions & discussion", 15,
             WHITE, align=PP_ALIGN.CENTER)
    add_text(slide, 8.35, 6.15, 3.45, 0.3,
             "PROJECT PRESENTATION  /  [ACADEMIC YEAR]",
             9, MUTED, True, align=PP_ALIGN.CENTER)
    mark_animation_target(slide, anim)

    prs.save(OUTPUT)
    subprocess.run(
        [
            "powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass",
            "-File", str(ROOT / "embed_powerpoint_animations.ps1"),
            str(OUTPUT),
        ],
        check=True,
    )
    return OUTPUT


if __name__ == "__main__":
    print(build_deck())
