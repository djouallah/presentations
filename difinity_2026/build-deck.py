"""Build the DIFINITY 2026 deck on the official template, from the material in this folder.

    PYTHONPATH=<dir with python-pptx> python build-deck.py

Never edit the .pptx by hand: change this file (or the material) and rebuild.
Images come from captures/ (capture.py), tests/, slides/; the video from captures/.
"""
import pathlib
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.oxml.ns import qn
from lxml import etree

HERE = pathlib.Path(__file__).parent
TEMPLATE = HERE / "dbt-for-powerbi" / "00 Template Difinity 2026_.pptx"
OUT = HERE / "python-notebooks-in-fabric.pptx"
C = HERE / "captures"

prs = Presentation(TEMPLATE)
LAYOUT = {l.name: l for l in prs.slide_layouts}
INK, GREEN, GREY = RGBColor(0x1F, 0x29, 0x37), RGBColor(0x15, 0x80, 0x3D), RGBColor(0x6B, 0x72, 0x80)

# content area under the template's banner and title, above its footer
TOP, BOTTOM, LEFT, RIGHT = 1.95, 6.85, 0.6, 12.73


def fit(slide, path, x, y, w, h, crop_bottom=0.0):
    iw, ih = Image.open(path).size
    ih_eff = ih * (1 - crop_bottom)
    r = min(w / iw, h / ih_eff)
    pw, ph = iw * r, ih_eff * r
    pic = slide.shapes.add_picture(str(path), Inches(x + (w - pw) / 2), Inches(y + (h - ph) / 2), Inches(pw), Inches(ph))
    if crop_bottom:
        pic.crop_bottom = crop_bottom
        pic.height = Inches(ph)
    return pic


def titled(title, notes=""):
    s = prs.slides.add_slide(LAYOUT["Title Only"])
    s.shapes.title.text = title
    for p in s.shapes.title.text_frame.paragraphs:
        for r in p.runs:
            r.font.size = Pt(38 if len(title) <= 46 else 32)
    if notes:
        s.notes_slide.notes_text_frame.text = notes
    return s


def one(title, path, notes="", crop_bottom=0.0):
    s = titled(title, notes)
    fit(s, path, LEFT, TOP, RIGHT - LEFT, BOTTOM - TOP, crop_bottom)
    return s


def two(title, left, right, notes=""):
    """Two images: stacked or side by side, whichever shows them bigger."""
    s = titled(title, notes)
    W, H, gap = RIGHT - LEFT, BOTTOM - TOP, 0.25
    (w1, h1), (w2, h2) = Image.open(left).size, Image.open(right).size
    side = min((W - gap) / (w1 + w2 * h1 / h2), H / h1)          # same height, side by side
    stack = min(W / max(w1, w2), (H - gap) / (h1 + h2))           # same scale, one above the other
    if side * w1 >= stack * w1:
        r1, r2 = side, side * h1 / h2
        x = LEFT + (W - (w1 * r1 + gap + w2 * r2)) / 2
        s.shapes.add_picture(str(left), Inches(x), Inches(TOP + (H - h1 * r1) / 2), Inches(w1 * r1), Inches(h1 * r1))
        s.shapes.add_picture(str(right), Inches(x + w1 * r1 + gap), Inches(TOP + (H - h2 * r2) / 2), Inches(w2 * r2), Inches(h2 * r2))
    else:
        y = TOP + (H - (h1 + h2) * stack - gap) / 2
        s.shapes.add_picture(str(left), Inches(LEFT + (W - w1 * stack) / 2), Inches(y), Inches(w1 * stack), Inches(h1 * stack))
        s.shapes.add_picture(str(right), Inches(LEFT + (W - w2 * stack) / 2), Inches(y + h1 * stack + gap), Inches(w2 * stack), Inches(h2 * stack))
    return s


def full(path, notes=""):
    """A finished 16:9 slide image, placed under the template's banner."""
    s = prs.slides.add_slide(LAYOUT["Blank"])
    fit(s, path, LEFT, 0.85, RIGHT - LEFT, 6.05)
    if notes:
        s.notes_slide.notes_text_frame.text = notes
    return s


def statement(lines, notes=""):
    """One or two big sentences; a (text, colour) pair per line."""
    s = prs.slides.add_slide(LAYOUT["Blank"])
    tb = s.shapes.add_textbox(Inches(1.0), Inches(1.6), Inches(11.33), Inches(4.6))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    for i, (text, colour) in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.CENTER
        p.space_after = Pt(18)
        r = p.add_run()
        r.text = text
        r.font.size = Pt(48)
        r.font.bold = True
        r.font.color.rgb = colour
    if notes:
        s.notes_slide.notes_text_frame.text = notes
    return s


# ---- native shapes for the animated slides. A shape named a<k>_... fades in on click k (animate.ps1). ----
def rgb(h):
    return RGBColor.from_string(h.lstrip("#"))


def box(s, name, x, y, w, h, fill=None, line=None, width=2.0, dash=False, kind=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.18):
    sh = s.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.name = name
    if kind == MSO_SHAPE.ROUNDED_RECTANGLE:
        sh.adjustments[0] = min(0.5, radius / min(w, h))
    if fill:
        sh.fill.solid(); sh.fill.fore_color.rgb = rgb(fill)
    else:
        sh.fill.background()
    if line:
        sh.line.color.rgb = rgb(line); sh.line.width = Pt(width)
        if dash:
            sh.line.dash_style = MSO_LINE_DASH_STYLE.DASH
    else:
        sh.line.fill.background()
    sh.shadow.inherit = False
    sh.text_frame.text = ""
    return sh


def text(s, name, x, y, w, h, lines, size=14, color="#1F2937", bold=False, align=PP_ALIGN.LEFT, font=None,
         anchor=MSO_ANCHOR.TOP, spacing=None):
    """lines: a string, or a list of lines; a line is a string or a list of (text, colour, bold) runs."""
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tb.name = name
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.05)
    tf.margin_top = tf.margin_bottom = Inches(0.02)
    for i, ln in enumerate([lines] if isinstance(lines, str) else lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        if spacing:
            p.space_after = Pt(spacing)
        for t, c, b in ([(ln, color, bold)] if isinstance(ln, str) else ln):
            r = p.add_run()
            r.text = t
            r.font.size = Pt(size); r.font.bold = b; r.font.color.rgb = rgb(c)
            if font:
                r.font.name = font
    return tb


def arrow(s, name, x1, y1, x2, y2, color, width=2.5, both=False):
    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.name = name
    c.line.color.rgb = rgb(color); c.line.width = Pt(width)
    ln = c.line._get_or_add_ln()
    if both:
        etree.SubElement(ln, qn("a:headEnd"), type="triangle", w="med", len="med")
    etree.SubElement(ln, qn("a:tailEnd"), type="triangle", w="med", len="med")
    return c


def chip(s, name, x, y, w, h, label, color, size=15, dash=False, fill="#FFFFFF", sub=None):
    b = box(s, name, x, y, w, h, fill=fill, line=color, width=2.25, dash=dash)
    tf = b.text_frame
    tf.margin_left = tf.margin_right = Inches(0.06)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = label
    r.font.size = Pt(size); r.font.bold = True; r.font.color.rgb = rgb("#1F2937")
    if sub:
        p2 = tf.add_paragraph(); p2.alignment = PP_ALIGN.CENTER
        r2 = p2.add_run(); r2.text = sub
        r2.font.size = Pt(size - 4); r2.font.color.rgb = rgb("#6B7280")
    return b


def lakehouse_slide():
    s = titled("Fabric is a lakehouse",
               "Click 1: OneLake, one copy of your data, as open files. Click 2: compute is what runs on top of it; "
               "DuckDB, Polars and Sail are single node, a pip install in a Python notebook. The SQL endpoint and Power BI only read. "
               "Click 3: every engine works on the same files. Click 4: your laptop runs the same small engines; all it needs is a token. "
               "Click 5: storage is not the engine.")
    # 1. Fabric and OneLake
    box(s, "a1_fabric", 0.6, 1.95, 9.75, 4.3, line="#4F8CFF", width=1.75, dash=True, radius=0.3)
    text(s, "a1_fabric_t", 0.8, 2.0, 3, 0.35, "Microsoft Fabric", 13, "#4F8CFF", True)
    box(s, "a1_onelake", 0.9, 4.7, 9.15, 1.35, fill="#0B6FC9", radius=0.22)
    text(s, "a1_onelake_t", 1.05, 4.75, 3, 0.45, "OneLake", 20, "#FFFFFF", True)
    text(s, "a1_onelake_s", 5.0, 4.8, 4.9, 0.4, "one copy, open files (Delta / Iceberg)", 13, "#DCEBFF", align=PP_ALIGN.RIGHT)
    for i, n in enumerate(["dim_region", "fct_scada", "fct_price", "dim_duid", "fct_summary", "dim_calendar", "fct_rooftop", "fct_region"]):
        b = box(s, f"a1_tile{i}", 1.05 + i * 1.12, 5.35, 1.02, 0.5, fill="#DCEBFF", radius=0.08)
        text(s, f"a1_tile{i}_t", 1.05 + i * 1.12, 5.35, 1.02, 0.5, n, 9, "#0B3FB8", align=PP_ALIGN.CENTER, font="Consolas",
             anchor=MSO_ANCHOR.MIDDLE)
    # 2. compute on top
    engines = [("Spark", "#EA580C", False), ("DuckDB", "#0D9488", False), ("Polars", "#7C3AED", False), ("Sail", "#DB2777", False),
               ("SQL endpoint", "#2563EB", True), ("Power BI", "#CA8A04", True)]
    w, gap = 1.36, (9.15 - 6 * 1.36) / 5
    xs = [0.9 + i * (w + gap) for i in range(6)]
    box(s, "a2_group", xs[1] - 0.1, 2.38, 3 * w + 2 * gap + 0.2, 1.22, fill="#ECFEFF", line="#22D3EE", width=1.5, radius=0.2)
    text(s, "a2_group_t", xs[1] - 0.1, 2.42, 3 * w + 2 * gap + 0.2, 0.3, "single node · pip install in a Python notebook", 11,
         "#0E7490", True, PP_ALIGN.CENTER)
    for i, (n, c, ro) in enumerate(engines):
        chip(s, f"a2_eng{i}", xs[i], 2.8, w, 0.65, n, c, 14 if len(n) < 9 else 12, dash=ro)
        if ro:
            text(s, f"a2_ro{i}", xs[i], 2.45, w, 0.3, "read only", 11, c, True, PP_ALIGN.CENTER)
    # 3. every engine works on the same files
    for i, (n, c, ro) in enumerate(engines):
        cx = xs[i] + w / 2
        if ro:
            arrow(s, f"a3_flow{i}", cx, 4.7, cx, 3.45, c)
        else:
            arrow(s, f"a3_flow{i}", cx, 3.45, cx, 4.7, c, both=True)
    # 4. the laptop, outside Azure, with a token
    box(s, "a4_token", 11.0, 2.3, 1.3, 0.45, fill="#E81CC9", kind=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.22)
    text(s, "a4_token_t", 11.0, 2.3, 1.3, 0.45, "token", 14, "#FFFFFF", True, PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    box(s, "a4_screen", 10.65, 2.95, 2.0, 1.75, fill="#1F2937", line="#E81CC9", width=2.25, radius=0.1)
    box(s, "a4_base", 10.45, 4.7, 2.4, 0.16, fill="#374151", radius=0.05)
    for i, (n, c) in enumerate([("DuckDB", "#0D9488"), ("Polars", "#7C3AED"), ("Sail", "#DB2777")]):
        chip(s, f"a4_eng{i}", 10.8, 3.08 + i * 0.52, 1.7, 0.42, n, c, 12)
    text(s, "a4_lbl", 10.45, 4.92, 2.4, 0.6, [[("Your laptop", "#1F2937", True)], [("outside Azure", "#6B7280", False)]], 13,
         align=PP_ALIGN.CENTER)
    arrow(s, "a4_beam", 10.6, 5.2, 10.05, 5.2, "#E81CC9", 3, both=True)
    # 5. the line
    text(s, "a5_line", 0.6, 6.28, 12.2, 0.5, "Storage is not the engine.", 26, "#15803D", True, PP_ALIGN.CENTER)
    return s


def workflow_slide():
    s = titled("Here is my workflow",
               "Click 1: you, VS Code and a spec in plain English: what I have, what I want, the business rules, and how it's built: the architecture is my call, not the agent's. "
               "Click 2: the AI agent, Copilot, Claude, whatever, writes the tests first, then the SQL. "
               "Click 3: dbt runs it on my laptop; I read the tests, not the SQL. "
               "Click 4: git, then the Fabric CLI ships it: lakehouse, notebook, pipeline. "
               "Click 5: every morning the pipeline runs dbt; the table is built only if the tests pass, then Power BI reads it.")
    MONO = "Consolas"
    # 1. you, VS Code, the spec
    box(s, "a1_head", 0.72, 3.15, 0.62, 0.62, fill="#FCE7F3", line="#E81CC9", width=2.25, kind=MSO_SHAPE.OVAL)
    box(s, "a1_body", 0.5, 3.85, 1.06, 0.85, fill="#FCE7F3", line="#E81CC9", width=2.25, kind=MSO_SHAPE.ROUND_2_SAME_RECTANGLE)
    text(s, "a1_you", 0.4, 4.75, 1.26, 0.4, "You", 16, "#1F2937", True, PP_ALIGN.CENTER)
    box(s, "a1_win", 1.85, 1.95, 6.4, 4.45, fill="#1E1E1E", line="#3B4466", width=1.25, radius=0.1)
    box(s, "a1_bar", 1.85, 1.95, 6.4, 0.3, fill="#2D2D30", kind=MSO_SHAPE.RECTANGLE)
    text(s, "a1_bar_t", 1.85, 1.95, 6.4, 0.3, "Visual Studio Code", 10, "#9CA3AF", align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    box(s, "a1_explorer", 1.85, 2.25, 1.7, 2.8, fill="#252526", kind=MSO_SHAPE.RECTANGLE)
    box(s, "a1_agentpane", 6.0, 2.25, 2.25, 2.8, fill="#232428", kind=MSO_SHAPE.RECTANGLE)
    box(s, "a1_termpane", 3.55, 5.05, 4.7, 1.35, fill="#181818", kind=MSO_SHAPE.RECTANGLE)
    text(s, "a1_lbl1", 1.92, 2.3, 1.6, 0.25, "EXPLORER", 8, "#8A94B2", True)
    text(s, "a1_lbl2", 3.62, 2.3, 2.3, 0.25, "spec.md", 9, "#E5E7EB", True)
    text(s, "a1_lbl3", 6.07, 2.3, 2.1, 0.25, "AI AGENT", 8, "#8A94B2", True)
    text(s, "a1_lbl4", 3.62, 5.08, 2.3, 0.25, "TERMINAL", 8, "#8A94B2", True)
    text(s, "a1_file0", 1.92, 2.6, 1.6, 0.25, "spec.md", 10, "#E5E7EB")
    H, T, R = "#60A5FA", "#D4D8E6", "#FBBF24"
    text(s, "a1_spec", 3.62, 2.6, 2.35, 2.4,
         [[("## What I have", H, True)], [("sales.csv, one row per sale", T, False)],
          [("## What I want", H, True)], [("sales by city and month", T, False)],
          [("## Business rules", H, True)], [("- click & collect: Sale only", R, False)],
          [("- ignore test stores", R, False)], [("- amount never negative", R, False)],
          [("## How it's built", H, True)], [("- dbt on Polars, Delta", T, False)], [("- deploy with fab CLI", T, False)]], 10, font=MONO)
    # 2. the agent writes the tests, then the SQL
    text(s, "a2_files", 1.92, 2.85, 1.65, 1.5,
         [[("stg_sales.sql ", "#C9D1E8", False), ("A", "#4ADE80", True)],
          [("sales_by_city.sql ", "#C9D1E8", False), ("A", "#4ADE80", True)],
          [("schema.yml ", "#C9D1E8", False), ("A", "#4ADE80", True)],
          [("totals_add_up.sql ", "#C9D1E8", False), ("A", "#4ADE80", True)],
          [("deploy.ps1 ", "#C9D1E8", False), ("A", "#4ADE80", True)]], 10, spacing=2)
    box(s, "a2_ask", 6.1, 2.6, 2.05, 0.6, fill="#2A2F45", line="#3B4466", width=1)
    text(s, "a2_ask_t", 6.15, 2.62, 1.95, 0.56, "Read spec.md. Write the tests first, then the SQL.", 9.5, "#E5E7EB",
         anchor=MSO_ANCHOR.MIDDLE)
    box(s, "a2_done", 6.1, 3.3, 2.05, 1.3, fill="#14302A", line="#2DD4BF", width=1.25)
    text(s, "a2_done_t", 6.15, 3.33, 1.95, 1.25,
         [[("Done:", "#E5E7EB", True)], "• 12 tests from the rules", "• 2 SQL models (dbt)", "• deploy.ps1 (fab CLI)"],
         9.5, "#E5E7EB", anchor=MSO_ANCHOR.MIDDLE)
    text(s, "a2_who", 6.07, 4.68, 2.15, 0.3, "Copilot, Claude, any agent", 8.5, "#8A94B2")
    # 3. dbt on the laptop
    text(s, "a3_dbt", 3.62, 5.35, 4.55, 0.45,
         [[("> ", "#8A94B2", False), ("dbt build", "#E5E7EB", False)],
          [("  Done. ", "#8A94B2", False), ("PASS=12", "#4ADE80", True), ("  ERROR=0", "#8A94B2", False)]], 10.5, font=MONO)
    # 4. git and the Fabric CLI
    text(s, "a4_fab", 3.62, 5.82, 4.55, 0.5,
         [[("> ", "#8A94B2", False), ("git commit && ./deploy.ps1", "#E5E7EB", False)],
          [("  fab deploy ", "#8A94B2", False), ("✓", "#4ADE80", True), ("  fab job run ", "#8A94B2", False), ("✓", "#4ADE80", True),
           ("  schedule ", "#8A94B2", False), ("✓", "#4ADE80", True)]], 10.5, font=MONO)
    box(s, "a4_frame", 9.05, 1.95, 3.8, 4.45, line="#4F8CFF", width=1.75, dash=True, radius=0.3)
    text(s, "a4_frame_t", 9.25, 2.0, 3, 0.35, "Microsoft Fabric", 13, "#4F8CFF", True)
    arrow(s, "a4_ship", 8.3, 6.05, 9.0, 6.05, "#E81CC9", 3.5)
    box(s, "a4_cli", 8.2, 5.45, 1.0, 0.38, fill="#E81CC9", radius=0.19)
    text(s, "a4_cli_t", 8.2, 5.45, 1.0, 0.38, "fab CLI", 12, "#FFFFFF", True, PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    chip(s, "a4_pipe", 9.3, 2.45, 3.3, 0.65, "Pipeline", "#CA8A04", 14, sub="run_stores · 30 min timeout")
    chip(s, "a4_nb", 9.3, 3.3, 3.3, 0.65, "Notebook", "#7C3AED", 14, sub="dbt build, on Polars")
    box(s, "a4_lh", 9.3, 4.15, 3.3, 0.95, fill="#0B6FC9", radius=0.18)
    text(s, "a4_lh_t", 9.42, 4.17, 3, 0.4, "Lakehouse", 15, "#FFFFFF", True)
    # 5. every morning
    box(s, "a5_sched", 11.45, 2.22, 1.3, 0.36, fill="#FBBF24", radius=0.18)
    text(s, "a5_sched_t", 11.45, 2.22, 1.3, 0.36, "daily 06:00", 11, "#1F2937", True, PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    arrow(s, "a5_r1", 10.95, 3.1, 10.95, 3.3, "#CA8A04", 3)
    arrow(s, "a5_r2", 10.95, 3.95, 10.95, 4.15, "#7C3AED", 3)
    box(s, "a5_tbl", 9.42, 4.58, 3.06, 0.38, fill="#DCEBFF", radius=0.08)
    text(s, "a5_tbl_t", 9.45, 4.58, 3.0, 0.38, [[("mart.sales_by_city  ", "#0B3FB8", False), ("✓ tested", "#15803D", True)]], 10.5,
         font=MONO, anchor=MSO_ANCHOR.MIDDLE, align=PP_ALIGN.CENTER)
    arrow(s, "a5_r3", 10.95, 5.1, 10.95, 5.5, "#CA8A04", 3)
    chip(s, "a5_pbi", 9.3, 5.5, 3.3, 0.65, "Power BI", "#CA8A04", 14, dash=True, sub="reads the tested table")
    # 6. the line
    text(s, "a6_line", 0.6, 6.42, 12.2, 0.45, "You understand. AI writes. dbt checks.", 24, "#15803D", True, PP_ALIGN.CENTER)
    return s


def engines_slide():
    s = titled("Pick your engine",
               "Same SQL, same tests. Only the engine changes. Click 1: plenty of capacity, Spark or the Warehouse: it's supported, if it breaks you open a ticket. "
               "Click 2: small capacity, DuckDB, today. Click 3: Polars runs the demo today; give it a couple of months. "
               "Click 4: have PySpark code? Watch Sail.")
    cards = [("PLENTY OF CAPACITY", "Fabric Spark or the Warehouse", "The safe choice", "#1D4ED8", "#F8FBFF", "#BFDBFE",
              "It's supported. If it breaks, you open a ticket."),
             ("SMALL CAPACITY", "DuckDB", "Today", "#15803D", "#F6FEF8", "#86EFAC",
              "Runs in a Python notebook. Cheap, and it just works."),
             ("FAST ALREADY", "Polars", "Give it a couple of months", "#B45309", "#FFFFFF", "#E5E7EB",
              "Runs the demo today; the Fabric integration is still maturing."),
             ("HAVE PYSPARK CODE?", "Sail", "Pay attention", "#6D28D9", "#FFFFFF", "#E5E7EB",
              "Runs PySpark on one machine, no cluster. Moving fast.")]
    gap = 0.25
    w = (RIGHT - LEFT - 3 * gap) / 4
    for i, (when, name, verdict, c, fill, line, why) in enumerate(cards):
        x, k = LEFT + i * (w + gap), i + 1
        box(s, f"a{k}_card", x, 2.45, w, 4.3, fill=fill, line=line, width=2, radius=0.2)
        text(s, f"a{k}_when", x + 0.2, 2.65, w - 0.4, 0.5, when, 12, "#6B7280", True)
        text(s, f"a{k}_name", x + 0.2, 3.15, w - 0.4, 1.1, name, 24, "#1F2937", True)
        text(s, f"a{k}_verdict", x + 0.2, 4.3, w - 0.4, 0.8, verdict, 18, c, True)
        text(s, f"a{k}_why", x + 0.2, 5.45, w - 0.4, 1.2, why, 14, "#374151")
    return s


def team_slide():
    s = titled("When you're a team",
               "Click 1: same repo, everyone works on a branch and opens a pull request. "
               "Click 2: every pull request runs dbt build and the tests on a GitHub runner, and someone else approves it. "
               "Click 3: merge to main, and GitHub Actions deploys with the same Fabric CLI script. OIDC: no secret stored anywhere. "
               "Click 4: nobody deploys from a laptop. analytics-as-code already works this way.")
    # 1. people, branches, pull requests into one repo
    box(s, "a1_repo", 3.95, 1.95, 4.75, 4.45, fill="#F9FAFB", line="#1F2937", width=1.75, radius=0.25)
    text(s, "a1_repo_t", 4.15, 2.0, 4.3, 0.4, "GitHub · one repo", 14, "#1F2937", True)
    people = [("Ana", "#E81CC9", "PR #12  add the refunds rule"), ("Ben", "#0D9488", "PR #13  a new city: Tauranga"),
              ("You", "#7C3AED", "PR #14  fix a test")]
    for i, (who, c, pr) in enumerate(people):
        cy = 2.8 + i * 0.85
        box(s, f"a1_head{i}", 0.8, cy - 0.42, 0.36, 0.36, fill="#FFFFFF", line=c, width=2, kind=MSO_SHAPE.OVAL)
        box(s, f"a1_body{i}", 0.68, cy - 0.02, 0.6, 0.4, fill="#FFFFFF", line=c, width=2, kind=MSO_SHAPE.ROUND_2_SAME_RECTANGLE)
        text(s, f"a1_name{i}", 1.4, cy - 0.38, 1.5, 0.35, who, 15, "#1F2937", True)
        text(s, f"a1_branch{i}", 1.4, cy - 0.05, 1.6, 0.3, "VS Code + agent", 10.5, "#6B7280")
        arrow(s, f"a1_push{i}", 2.95, cy, 4.15, cy, c, 2.5)
        box(s, f"a1_pr{i}", 4.15, cy - 0.3, 4.35, 0.6, fill="#FFFFFF", line=c, width=1.75, radius=0.12)
        text(s, f"a1_pr{i}_t", 4.25, cy - 0.3, 2.6, 0.6, pr, 11.5, "#1F2937", anchor=MSO_ANCHOR.MIDDLE)
        # 2. checks on every pull request
        text(s, f"a2_ok{i}", 6.75, cy - 0.3, 1.7, 0.6, [[("✓ tests  ", "#15803D", True), ("✓ review", "#15803D", True)]], 11,
             align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE)
    box(s, "a2_ci", 4.15, 4.85, 4.35, 0.55, fill="#F0FDF4", line="#16A34A", width=1.5, radius=0.12)
    text(s, "a2_ci_t", 4.15, 4.85, 4.35, 0.55, "every PR: dbt build + tests on a runner, a second pair of eyes", 10.5, "#166534",
         True, PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    # 3. merge to main, GitHub Actions deploys
    arrow(s, "a3_merge", 6.32, 5.4, 6.32, 5.6, "#1F2937", 2.5)
    box(s, "a3_main", 4.15, 5.6, 4.35, 0.6, fill="#1F2937", radius=0.12)
    text(s, "a3_main_t", 4.15, 5.6, 4.35, 0.6, [[("main", "#FFFFFF", True), ("  →  GitHub Actions deploys · OIDC, no secret", "#D1D5DB", False)]],
         10.5, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    arrow(s, "a3_ship", 8.5, 5.9, 9.25, 5.9, "#E81CC9", 3.5)
    box(s, "a3_cli", 8.4, 5.32, 0.95, 0.36, fill="#E81CC9", radius=0.18)
    text(s, "a3_cli_t", 8.4, 5.32, 0.95, 0.36, "fab CLI", 11, "#FFFFFF", True, PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    box(s, "a3_fabric", 9.25, 1.95, 3.55, 4.45, line="#4F8CFF", width=1.75, dash=True, radius=0.3)
    text(s, "a3_fabric_t", 9.45, 2.0, 3, 0.35, "Microsoft Fabric", 13, "#4F8CFF", True)
    chip(s, "a3_pipe", 9.5, 2.5, 3.05, 0.65, "Pipeline", "#CA8A04", 14, sub="runs dbt every morning")
    chip(s, "a3_nb", 9.5, 3.35, 3.05, 0.65, "Notebook", "#7C3AED", 14, sub="dbt build, on Polars")
    box(s, "a3_lh", 9.5, 4.2, 3.05, 0.75, fill="#0B6FC9", radius=0.18)
    text(s, "a3_lh_t", 9.5, 4.2, 3.05, 0.75, "Lakehouse", 15, "#FFFFFF", True, PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    arrow(s, "a3_r", 11.02, 4.95, 11.02, 5.4, "#CA8A04", 3)
    chip(s, "a3_pbi", 9.5, 5.4, 3.05, 0.65, "Power BI", "#CA8A04", 14, dash=True, sub="reads the tested tables")
    # 4. the line
    text(s, "a4_line", 0.6, 6.42, 12.2, 0.45, "Nobody deploys from a laptop. Tests and a review first.", 24, "#15803D", True,
         PP_ALIGN.CENTER)
    return s


def three_jobs_slide():
    s = titled("Python in a notebook has three jobs",
               "Click 1: ingestion, getting data in; the one place where you write code. "
               "Click 2: orchestration; the notebook runs dbt, and the SQL runs in Spark or the Warehouse. "
               "Click 3: the engine itself; the notebook runs dbt and the SQL runs right there, in DuckDB or Polars. "
               "Transformations are never Python: they are SQL, run by dbt.")
    jobs = [("1", "Ingestion", "Get data in: download, unzip, call an API.", "The one place you write code.", "#DB2777"),
            ("2", "Orchestration", "Run dbt. The SQL runs in Spark or the Warehouse.", "The notebook just waits.", "#CA8A04"),
            ("3", "The engine", "Run dbt. The SQL runs in the notebook itself.", "DuckDB or Polars.", "#0D9488")]
    gap = 0.35
    w = (RIGHT - LEFT - 2 * gap) / 3
    for i, (n, name, what, note, c) in enumerate(jobs):
        x, k = LEFT + i * (w + gap), i + 1
        box(s, f"a{k}_card", x, 2.2, w, 3.9, fill="#FFFFFF", line=c, width=2.5, radius=0.22)
        box(s, f"a{k}_num", x + 0.3, 2.5, 0.7, 0.7, fill=c, kind=MSO_SHAPE.OVAL)
        text(s, f"a{k}_num_t", x + 0.3, 2.5, 0.7, 0.7, n, 24, "#FFFFFF", True, PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        text(s, f"a{k}_name", x + 0.3, 3.4, w - 0.6, 0.6, name, 28, "#1F2937", True)
        text(s, f"a{k}_what", x + 0.3, 4.1, w - 0.6, 1.0, what, 17, "#374151")
        text(s, f"a{k}_note", x + 0.3, 5.25, w - 0.6, 0.6, note, 16, c, True)
    text(s, "a4_line", 0.6, 6.3, 12.2, 0.5, "Transformations are SQL. Always.", 26, "#15803D", True, PP_ALIGN.CENTER)
    return s


def spark_dwh_slide():
    s = titled("Spark or the Warehouse: the notebook only orchestrates",
               "Click 1: small capacity, what you saw in the demo: the pipeline starts a Python notebook, dbt runs the SQL "
               "right there on Polars or DuckDB, and writes to the lakehouse. "
               "Click 2: plenty of capacity: the same Python notebook runs dbt, but dbt sends the SQL to Spark (dbt-fabricspark) "
               "or the Warehouse (dbt-fabric) and waits. The notebook does no work, it orchestrates. "
               "Click 3: same spec, same tests, same deploy. Only the engine changes.")
    W = (RIGHT - LEFT - 0.35) / 2
    panels = [(LEFT, "Small capacity: the notebook is the engine", "#0D9488"),
              (LEFT + W + 0.35, "Spark or the Warehouse: the notebook orchestrates", "#CA8A04")]
    for k, (x, head, c) in enumerate(panels, 1):
        box(s, f"a{k}_panel", x, 1.95, W, 4.35, fill="#F9FAFB", line="#D1D5DB", width=1.25, radius=0.25)
        text(s, f"a{k}_head", x + 0.25, 2.02, W - 0.5, 0.4, head, 14, c, True)
        cx, iw = x + 0.4, W - 0.8
        chip(s, f"a{k}_pipe", cx, 2.5, iw, 0.55, "Pipeline", "#CA8A04", 14, sub="daily, with a timeout")
        arrow(s, f"a{k}_r1", x + W / 2, 3.05, x + W / 2, 3.3, "#CA8A04", 3)
        if k == 1:
            chip(s, f"a{k}_nb", cx, 3.3, iw, 1.65, "Python notebook: dbt + Polars", "#0D9488", 15,
                 fill="#F0FDFA", sub="the SQL runs here, in the notebook")
            arrow(s, f"a{k}_r2", x + W / 2, 4.95, x + W / 2, 5.35, "#0D9488", 3)
            box(s, f"a{k}_store", cx, 5.35, iw, 0.7, fill="#0B6FC9", radius=0.18)
            text(s, f"a{k}_store_t", cx, 5.35, iw, 0.7, "Lakehouse", 15, "#FFFFFF", True, PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        else:
            chip(s, f"a{k}_nb", cx, 3.3, iw, 0.7, "Python notebook: dbt", "#7C3AED", 15, sub="sends the SQL, waits")
            hw = (iw - 0.2) / 2
            arrow(s, f"a{k}_r2a", cx + hw / 2, 4.0, cx + hw / 2, 4.25, "#EA580C", 3)
            arrow(s, f"a{k}_r2b", cx + hw + 0.2 + hw / 2, 4.0, cx + hw + 0.2 + hw / 2, 4.25, "#2563EB", 3)
            chip(s, f"a{k}_spark", cx, 4.25, hw, 0.7, "Spark", "#EA580C", 15, sub="dbt-fabricspark")
            chip(s, f"a{k}_dwh", cx + hw + 0.2, 4.25, hw, 0.7, "Warehouse", "#2563EB", 15, sub="dbt-fabric")
            arrow(s, f"a{k}_r3a", cx + hw / 2, 4.95, cx + hw / 2, 5.35, "#EA580C", 3)
            arrow(s, f"a{k}_r3b", cx + hw + 0.2 + hw / 2, 4.95, cx + hw + 0.2 + hw / 2, 5.35, "#2563EB", 3)
            box(s, f"a{k}_store", cx, 5.35, iw, 0.7, fill="#0B6FC9", radius=0.18)
            text(s, f"a{k}_store_t", cx, 5.35, iw, 0.7, "Lakehouse / Warehouse", 15, "#FFFFFF", True, PP_ALIGN.CENTER,
                 anchor=MSO_ANCHOR.MIDDLE)
    text(s, "a3_line", 0.6, 6.38, 12.2, 0.45, "Same spec, same tests, same deploy. Only the engine changes.", 22, "#15803D", True,
         PP_ALIGN.CENTER)
    return s


def dag_slide():
    s = titled("dbt works out the order: the DAG",
               "The real project. Click 1: the source, the raw CSV the tills drop in the lakehouse Files. "
               "Click 2: stg_sales applies the business rules; it is ephemeral, inlined into the next step. "
               "Click 3: sales_by_city, the table Power BI reads. Each model names what it reads with ref(); from that, dbt builds the graph and the run order. "
               "Click 4: the tests hang off each step and run as part of the build. "
               "Click 5: a failing test stops everything after it, so only a tested table reaches Power BI.")
    nodes = [(0.6, "sales.csv", "source · lakehouse Files", "#6B7280", "#F3F4F6"),
             (3.75, "stg_sales", "ephemeral · business rules", "#7C3AED", "#F5F3FF"),
             (6.9, "sales_by_city", "table · mart", "#0B6FC9", "#EFF6FF"),
             (10.05, "Power BI", "reads the table", "#CA8A04", "#FFFFFF")]
    w, y, h = 2.65, 2.35, 0.95
    for k, (x, name, sub, c, fill) in enumerate(nodes, 1):
        step = 5 if k == 4 else k
        chip(s, f"a{step}_node{k}", x, y, w, h, name, c, 18, fill=fill, sub=sub, dash=(k == 4))
        if k > 1:
            arrow(s, f"a{step}_edge{k}", x - 0.5, y + h / 2, x - 0.02, y + h / 2, "#374151", 2.5)
    tests = {2: ["unique, not null id", "type is Sale", "city in the list", "store not null", "amount never negative"],
             3: ["one row per city and month", "totals add up", "no empty keys"]}
    for col, names in tests.items():
        x = nodes[col - 1][0]
        last = 3.7 + (len(names) - 1) * 0.52 + 0.2
        spine = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x + 0.25), Inches(y + h), Inches(x + 0.25), Inches(last))
        spine.name = f"a4_spine{col}"
        spine.line.color.rgb = rgb("#16A34A"); spine.line.width = Pt(1.5)
        for i, t in enumerate(names):
            ty = 3.7 + i * 0.52
            tick = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x + 0.25), Inches(ty + 0.2), Inches(x + 0.45), Inches(ty + 0.2))
            tick.name = f"a4_tick{col}{i}"
            tick.line.color.rgb = rgb("#16A34A"); tick.line.width = Pt(1.5)
            box(s, f"a4_t{col}{i}", x + 0.45, ty, w - 0.45, 0.4, fill="#F0FDF4", line="#16A34A", width=1.25, radius=0.1)
            text(s, f"a4_t{col}{i}_t", x + 0.5, ty, w - 0.55, 0.4, [[("✓ ", "#15803D", True), (t, "#166534", False)]], 11,
                 anchor=MSO_ANCHOR.MIDDLE)
    text(s, "a5_line", 0.6, 6.35, 12.2, 0.5, "Each model says what it reads, with ref(). dbt works out the order.", 22,
         "#15803D", True, PP_ALIGN.CENTER)
    return s


def break_rule_slide():
    s = titled("Break one business rule, see what catches it",
               "Click 1: the rule. Click and collect: the till logs a Sale, the warehouse logs the same coffee again as a Fulfilment. "
               "Click 2: same coffee, same money, count only the Sale. Click 3: remove that rule from the SQL and run dbt build. "
               "The obvious test, unique id, passes: different ids, no duplicate. Click 4: only the business-rule test fails, "
               "and dbt refuses to build the table. Click 5: the wrong numbers never reach Power BI.")
    # 1. the rule, with a real pair of rows
    text(s, "a1_lbl", LEFT, 1.95, 5.6, 0.35, "THE RULE", 12, "#6B7280", True)
    text(s, "a1_story", LEFT, 2.3, 5.6, 1.3,
         [[("You order a coffee on the app and pick it up in store: ", "#1F2937", False), ("click and collect", "#111827", True),
           (". The till logs a ", "#1F2937", False), ("Sale", "#111827", True), (". The warehouse logs it again as a ", "#1F2937", False),
           ("Fulfilment", "#111827", True), (".", "#1F2937", False)]], 15)
    rows = [("id", "Wellington, 23 Oct", "type", "amount", "#F3F4F6", "#6B7280"),
            ("T101170", "3 coffees", "Sale", "19.26", "#ECFDF5", "#1F2937"),
            ("T101171", "3 coffees", "Fulfilment", "19.26", "#FEF2F2", "#B91C1C")]
    cw = [1.15, 2.15, 1.3, 1.0]
    for r, (*cells, fill, c) in enumerate(rows):
        ry = 3.75 + r * 0.42
        box(s, f"a1_row{r}", LEFT, ry, sum(cw), 0.42, fill=fill, kind=MSO_SHAPE.RECTANGLE)
        cx = LEFT
        for j, v in enumerate(cells):
            text(s, f"a1_c{r}{j}", cx + 0.08, ry, cw[j] - 0.1, 0.42, v, 12, c, r == 0, font="Consolas", anchor=MSO_ANCHOR.MIDDLE)
            cx += cw[j]
    # 2. the rule, in one sentence
    box(s, "a2_rule", LEFT, 5.2, 5.6, 0.75, fill="#F0FDF4", radius=0.06)
    box(s, "a2_bar", LEFT, 5.2, 0.09, 0.75, fill="#16A34A", kind=MSO_SHAPE.RECTANGLE)
    text(s, "a2_rule_t", LEFT + 0.2, 5.2, 5.35, 0.75, "Same coffee, same money: count only the Sale rows.", 16, "#1F2937", True,
         anchor=MSO_ANCHOR.MIDDLE)
    # 3. remove the rule, run dbt build: the obvious tests pass
    X = 6.65
    text(s, "a3_lbl", X, 1.95, 6.1, 0.35, "REMOVE THAT RULE FROM THE SQL, RUN dbt build", 12, "#6B7280", True)
    box(s, "a3_term", X, 2.3, 6.08, 3.65, fill="#0F172A", radius=0.15)
    G, R, Y, D, W = "#4ADE80", "#F87171", "#FBBF24", "#64748B", "#CBD5E1"
    text(s, "a3_pass", X + 0.25, 2.45, 5.7, 1.9,
         [[("PASS ", G, True), ("unique transaction_id ", W, False), ("(different ids)", D, False)],
          [("PASS ", G, True), ("not_null transaction_id", W, False)],
          [("PASS ", G, True), ("not_null store_id", W, False)],
          [("PASS ", G, True), ("amount_never_negative", W, False)],
          [("PASS ", G, True), ("city in the list", W, False)]], 13, font="Consolas", spacing=3)
    # 4. the business-rule test fails, the table is not built
    box(s, "a4_hl", X + 0.12, 4.42, 5.84, 0.42, fill="#3B1F2B", radius=0.06)
    text(s, "a4_fail", X + 0.25, 4.42, 5.7, 0.42, [[("FAIL ", R, True), ("type must be Sale ", W, False), ("(Fulfilment rows)", D, False)]],
         13, font="Consolas", anchor=MSO_ANCHOR.MIDDLE)
    text(s, "a4_skip", X + 0.25, 4.9, 5.7, 0.9,
         [[("SKIP ", Y, True), ("mart.sales_by_city ", W, False), ("(not built)", D, False)],
          [("Done. PASS=5 ERROR=1 SKIP=6", D, False)]], 13, font="Consolas", spacing=3)
    # 5. the line
    text(s, "a5_line", 0.6, 6.25, 12.2, 0.55,
         [[("The obvious test passed. The business rule caught it. ", "#1F2937", True),
           ("The wrong numbers never reached Power BI.", "#15803D", True)]], 18, align=PP_ALIGN.CENTER)
    return s


def money_slide():
    s = titled("Show me the money",
               "Click 1: my actual Azure bill for Fabric, 14 to 30 November 2026: the capacity behind everything you saw today. "
               "Click 2: fourteen dollars seventy-four. Australian.")
    iw = 8.0
    ih = iw * 882 / 2359
    pic = s.shapes.add_picture(str(HERE / "fabric_cost.png"), Inches(LEFT), Inches(2.3), Inches(iw), Inches(ih))
    pic.name = "a1_bill"
    pic.line.color.rgb = rgb("#E5E7EB"); pic.line.width = Pt(1.5)
    text(s, "a1_cap", LEFT, 2.3 + ih + 0.1, iw, 0.4, "Azure cost analysis · Microsoft Fabric · 14 to 30 November 2026", 12, "#6B7280")
    text(s, "a2_big", 8.9, 2.4, 3.9, 1.5, "AU$14.74", 54, "#15803D", True, anchor=MSO_ANCHOR.MIDDLE)
    text(s, "a2_note", 8.9, 3.9, 3.9, 1.2, [[("My actual Fabric bill.", "#1F2937", True)], [("Two and a half weeks.", "#374151", False)]], 18)
    return s


def files_slide():
    s = titled("Files: read with a glob, write with COPY",
               "Click 1: once, on your laptop: a persistent secret. It stores no token, it says use az login, so you never do it again. "
               "Click 2: every CSV in the folder, with a glob: here 2,020 rows from Files/stores. "
               "Click 3: COPY writes it back to the lakehouse Files as Parquet, and reads it back. Plain SQL, from a laptop. "
               "Tested against the workshop demo lakehouse.")
    K, S, F, D, N = "#1D4ED8", "#047857", "#7C3AED", "#6B7280", "#1F2937"
    path = "'abfss://workshop@onelake.dfs.fabric.microsoft.com/demo.Lakehouse/Files"
    blocks = [
        (1, "ONCE, ON YOUR LAPTOP", 1.95, 0.75,
         [[("CREATE PERSISTENT SECRET IF NOT EXISTS ", K, True), ("onelake", N, False)],
          [("    (", N, False), ("TYPE ", K, True), ("azure, ", N, False), ("PROVIDER ", K, True), ("credential_chain, ", N, False),
           ("CHAIN ", K, True), ("'cli'", S, False), (", ", N, False), ("ACCOUNT_NAME ", K, True), ("'onelake'", S, False), (");", N, False)]]),
        (2, "EVERY CSV IN THE FOLDER", 3.15, 0.75,
         [[("SELECT ", K, True), ("filename, ", N, False), ("count", F, False), ("(*) ", N, False), ("AS ", K, True), ("rows", N, False)],
          [("FROM ", K, True), ("read_csv", F, False), ("(", N, False), (path + "/stores/*.csv'", S, False),
           (", filename = true) ", N, False), ("GROUP BY ALL", K, True), (";", N, False)]]),
        (3, "COPY BACK TO THE LAKEHOUSE, AS PARQUET", 4.75, 0.75,
         [[("COPY ", K, True), ("(", N, False), ("FROM ", K, True), ("read_csv", F, False), ("(", N, False),
           (path + "/stores/*.csv'", S, False), ("))", N, False)],
          [("  TO ", K, True), (path + "/copy/sales.parquet'", S, False), (";", N, False)]]),
    ]
    for k, lbl, y, h, code in blocks:
        text(s, f"a{k}_lbl", LEFT, y - 0.02, 8, 0.3, lbl, 11, D, True)
        box(s, f"a{k}_box", LEFT, y + 0.3, RIGHT - LEFT, h, fill="#F6F8FA", line="#E5E7EB", width=1, radius=0.1)
        text(s, f"a{k}_code", LEFT + 0.15, y + 0.3, RIGHT - LEFT - 0.3, h, code, 11.5, font="Consolas", anchor=MSO_ANCHOR.MIDDLE)
    text(s, "a2_out", LEFT + 0.15, 4.18, RIGHT - LEFT - 0.3, 0.35,
         [[("→ ", D, False), (".../Files/stores/sales.csv", N, False), ("   2020 rows", "#15803D", True)]], 12, font="Consolas")
    text(s, "a3_out", LEFT + 0.15, 5.78, RIGHT - LEFT - 0.3, 0.35,
         [[("→ ", D, False), ("SELECT count(*) FROM '.../Files/copy/*.parquet'", N, False), ("   2020 rows", "#15803D", True)]], 12,
         font="Consolas")
    text(s, "a3_line", 0.6, 6.3, 12.2, 0.5, "No notebook, no pipeline: SQL on the lakehouse Files, from a laptop.", 20, "#15803D", True,
         PP_ALIGN.CENTER)
    return s


def blob_slide():
    s = titled("Any file, as it is: read_blob",
               "Not only CSV and Parquet: any file, byte for byte. Click 1: read_blob reads a local PNG, COPY with FORMAT blob writes it "
               "to the lakehouse Files unchanged. Click 2: read_blob with a glob lists what is there, with the size. "
               "Tested: copied up and back down, byte-identical. The image is my Fabric bill; you'll see it at the end.")
    K, S, F, D, N = "#1D4ED8", "#047857", "#7C3AED", "#6B7280", "#1F2937"
    path = "'abfss://workshop@onelake.dfs.fabric.microsoft.com/demo.Lakehouse/Files/images"
    blocks = [
        (1, "A LOCAL IMAGE, UP TO THE LAKEHOUSE, UNCHANGED", 2.0,
         [[("COPY ", K, True), ("(", N, False), ("SELECT ", K, True), ("content ", N, False), ("FROM ", K, True), ("read_blob", F, False),
           ("(", N, False), ("'fabric_cost.png'", S, False), ("))", N, False)],
          [("  TO ", K, True), (path + "/fabric_cost.png'", S, False), (" (", N, False), ("FORMAT ", K, True), ("blob", N, False),
           (");", N, False)]]),
        (2, "WHAT IS THERE", 3.75,
         [[("SELECT ", K, True), ("filename, size ", N, False), ("FROM ", K, True), ("read_blob", F, False), ("(", N, False),
           (path + "/*.png'", S, False), (");", N, False)]]),
    ]
    for k, lbl, y, code in blocks:
        text(s, f"a{k}_lbl", LEFT, y - 0.02, 8, 0.3, lbl, 11, D, True)
        box(s, f"a{k}_box", LEFT, y + 0.3, RIGHT - LEFT, 0.75, fill="#F6F8FA", line="#E5E7EB", width=1, radius=0.1)
        text(s, f"a{k}_code", LEFT + 0.15, y + 0.3, RIGHT - LEFT - 0.3, 0.75, code, 11.5, font="Consolas", anchor=MSO_ANCHOR.MIDDLE)
    text(s, "a2_out", LEFT + 0.15, 4.85, RIGHT - LEFT - 0.3, 0.35,
         [[("→ ", D, False), (".../Files/images/fabric_cost.png", N, False), ("   121,147 bytes", "#15803D", True)]], 12, font="Consolas")
    text(s, "a3_line", 0.6, 5.9, 12.2, 0.5, "Any file, byte for byte: up to the lakehouse and back down.", 22, "#15803D", True,
         PP_ALIGN.CENTER)
    return s


def toolbox_slide():
    s = titled("Your toolbox: what to install",
               "Click 1: dbt runs your SQL in the right order, with the tests. Click 2: the engine is a dbt adapter: pick one, "
               "the SQL and the tests stay. Click 3: ingestion is the Python part. Click 4: sign in. Click 5: deploy with the Fabric CLI. "
               "Click 6: as a team, GitHub Actions with OIDC.")
    rows = [("Orchestration", "dbt-core", "runs the SQL in order, then the tests", "#CA8A04"),
            ("Engine: pick one", "dbt-duckdb · dbt-polars · dbt-fabricspark · dbt-fabric", "DuckDB · Polars · Spark · Warehouse", "#0D9488"),
            ("Ingestion", "plain Python · duckdb · pysail + pyspark-client", "download, unzip, call an API, load", "#DB2777"),
            ("Sign in", "az login · notebookutils", "on your laptop · inside Fabric", "#7C3AED"),
            ("Deployment", "ms-fabric-cli  (the fab command)", "notebook, pipeline, files, schedule", "#2563EB"),
            ("Team", "GitHub Actions + OIDC", "tests on every PR, deploy on merge", "#1F2937")]
    for k, (job, pkg, what, c) in enumerate(rows, 1):
        y = 1.95 + (k - 1) * 0.8
        box(s, f"a{k}_row", LEFT, y, RIGHT - LEFT, 0.7, fill="#F9FAFB", line="#E5E7EB", width=1, radius=0.12)
        box(s, f"a{k}_bar", LEFT, y, 0.12, 0.7, fill=c, kind=MSO_SHAPE.RECTANGLE)
        text(s, f"a{k}_job", LEFT + 0.3, y, 2.4, 0.7, job, 17, c, True, anchor=MSO_ANCHOR.MIDDLE)
        text(s, f"a{k}_pkg", LEFT + 2.8, y, 5.65, 0.7, pkg, 13, font="Consolas", anchor=MSO_ANCHOR.MIDDLE)
        text(s, f"a{k}_what", LEFT + 8.55, y, 3.5, 0.7, what, 13, "#6B7280", anchor=MSO_ANCHOR.MIDDLE)
    return s


def rollback_slide():
    s = titled("A run failed. What about the other tables?",
               "Click 1: the Warehouse has multi-table transactions: BEGIN TRAN, COMMIT, ROLLBACK. But dbt commits model by model, "
               "so a failed run does not undo the models before it. The lakehouse has no multi-table transaction. "
               "Click 2: so protect the report instead. Turn off 'Keep your Direct Lake data up to date' in the semantic model "
               "settings, or use Import, and let the pipeline refresh the model after dbt build. "
               "Click 3: everything green: refresh. Click 4: anything fails: no refresh, the report stays on the last good version. "
               "This holds back the report only: the SQL endpoint and other readers do see the new tables. "
               "And don't VACUUM away the files the model still points at.")
    W = (RIGHT - LEFT - 0.35) / 2
    for i, (head, a, b, c) in enumerate([("Warehouse", "Multi-table transactions in T-SQL", "but dbt commits model by model", "#2563EB"),
                                         ("Lakehouse", "No multi-table transaction", "each Delta table commits on its own", "#0B6FC9")]):
        x = LEFT + i * (W + 0.35)
        box(s, f"a1_card{i}", x, 1.95, W, 1.35, fill="#F9FAFB", line="#D1D5DB", width=1.25, radius=0.2)
        text(s, f"a1_head{i}", x + 0.25, 2.03, W - 0.5, 0.35, head, 14, c, True)
        text(s, f"a1_a{i}", x + 0.25, 2.4, W - 0.5, 0.4, a, 20, "#1F2937", True)
        text(s, f"a1_b{i}", x + 0.25, 2.84, W - 0.5, 0.35, b, 14, "#6B7280")
    text(s, "a2_lbl", LEFT, 3.55, 10, 0.4, "WHAT TO DO: REFRESH POWER BI ONLY IF EVERYTHING PASSED", 12, "#6B7280", True)
    chip(s, "a2_build", LEFT, 4.5, 3.2, 0.9, "dbt build", "#7C3AED", 18, sub="models + tests, in the pipeline")
    arrow(s, "a3_ok", 3.85, 4.75, 5.6, 4.4, "#16A34A", 3)
    text(s, "a3_ok_t", 3.8, 4.15, 1.6, 0.35, "all green", 13, "#15803D", True)
    chip(s, "a3_refresh", 5.65, 3.95, 3.2, 0.9, "Refresh the model", "#16A34A", 17, fill="#F0FDF4", sub="Semantic model refresh activity")
    arrow(s, "a3_r", 8.9, 4.4, 9.5, 4.4, "#16A34A", 3)
    chip(s, "a3_pbi", 9.55, 3.95, 3.18, 0.9, "New numbers", "#16A34A", 17, sub="in Power BI")
    arrow(s, "a4_ko", 3.85, 5.15, 5.6, 5.5, "#DC2626", 3)
    text(s, "a4_ko_t", 3.8, 5.4, 1.6, 0.35, "any failure", 13, "#B91C1C", True)
    chip(s, "a4_stop", 5.65, 5.1, 7.08, 0.9, "No refresh", "#DC2626", 17, fill="#FEF2F2", sub="the report stays on the last good version")
    text(s, "a4_line", 0.6, 6.3, 12.2, 0.5, "Direct Lake with automatic updates off, or Import.", 22, "#15803D", True, PP_ALIGN.CENTER)
    return s


def monday_slide():
    s = titled("What to do on Monday",
               "Five things, one click each. Your job is to understand the data and the business rules; the rest you can hand over, and check.")
    items = [("Write a spec: the data, what you want, the rules", "and the architecture: dbt, which engine, how it deploys"),
             ("Write the tests before the SQL", "read them in plain English: they are your business rules"),
             ("Transform in SQL; Python only to load", "or the agent writes 209 lines where 5 would do"),
             ("The agent that writes the code doesn't sign it off", "tests and a second pair of eyes do"),
             ("Refresh Power BI only when everything is green", "Direct Lake auto-update off, or Import")]
    for k, (head, sub) in enumerate(items, 1):
        y = 1.95 + (k - 1) * 0.97
        box(s, f"a{k}_num", LEFT, y + 0.12, 0.6, 0.6, fill="#15803D", kind=MSO_SHAPE.OVAL)
        text(s, f"a{k}_num_t", LEFT, y + 0.12, 0.6, 0.6, str(k), 20, "#FFFFFF", True, PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        text(s, f"a{k}_head", LEFT + 0.85, y + 0.04, 11, 0.45, head, 22, "#1F2937", True)
        text(s, f"a{k}_sub", LEFT + 0.85, y + 0.48, 11, 0.35, sub, 15, "#6B7280")
    return s


def architecture_slide():
    return one("Step 3: the architecture. You decide, not the agent", C / "excerpts/x_spec_ship.png",
               "The agent did not pick dbt, Polars or the Fabric CLI: I did, in the spec. Without this section it chooses for you.")


# 1. title: the template's own first slide
t = prs.slides[0]
t.shapes.title.text = "Getting Started with Python Notebooks in Microsoft Fabric"
for p in t.shapes.title.text_frame.paragraphs:
    for r in p.runs:
        r.font.size = Pt(48)
t.placeholders[1].text = "Mimoune Djouallah"

# 2. Fabric is a lakehouse: the animation
lakehouse_slide()

# 3-5. a token is all you need, attach the catalog, query
two("A token is all you need", C / "notebooks/attach_02.png", C / "notebooks/attach_07.png",
    "Left: in Fabric, upgrade DuckDB once. Right: the token. In Fabric it is already there; anywhere else it comes from az login. "
    "The catch: from a laptop it's slow and you pay egress. Laptop for development only.")
one("Attach the catalog", HERE / "shots/duckdb_UI.png",
    "DuckDB's own UI, on my laptop. One ATTACH, and every schema and table of the lakehouse is there. "
    "Friendly names work: workspace/lakehouse.Lakehouse. The token comes from az login, through an environment variable.")
files_slide()
blob_slide()

# 5-8. don't write code, except for ingestion
two("Same answer: 209 lines of Python, or 5 lines of SQL", C / "excerpts/x_overkill_py.png", C / "workflow/overkill_sql.png",
    "Left: what AI happily writes when nobody limits it, here 18 lines just to divide by 12. Right: the same result in SQL. "
    "Nobody will understand the left one in a couple of months.")
three_jobs_slide()
toolbox_slide()
one("Ingestion: the one place where writing code is fine", HERE / "ingestion_code.png",
    "The exception: getting data in. Here a Python function downloads ZIP files, retries what is transient, "
    "and extracts the CSVs. SQL can't do that; Python is great at it.")

# 10-16. the workflow: the story first, then the real files
workflow_slide()
one("Step 1: what I have and what I want", C / "excerpts/x_spec_want.png",
    "Start VS Code, a new folder, an agent (Copilot, Claude, whatever). Write a spec in plain English.")
one("Step 2: the business rules", C / "excerpts/x_spec_rules.png",
    "This is the part AI doesn't know: click and collect is logged twice, test transactions have no store.")
architecture_slide()
one("Step 4: the tests, before any SQL", C / "excerpts/x_tests.png",
    "The rules, written down as tests. You read these, not the SQL. From the spec: every transaction once; no Fulfilment rows; "
    "every sale has a store and one of the six cities; amount never negative; one row per city, category and month; "
    "the totals add up.")
two("Step 5: AI writes the SQL", C / "workflow/stg_sales.png", C / "workflow/sales_by_city.png",
    "Two short SELECTs. dbt runs them in order, then the tests.")
dag_slide()
one("Step 6: git and the Fabric CLI, from day one", C / "excerpts/x_fab.png",
    "Even alone: everything in git. One script deploys with the Fabric CLI: the lakehouse, the notebook, the pipeline, "
    "the files, a run and a daily schedule.")
two("A notebook launches dbt, a pipeline adds a timeout", C / "notebooks/launcher_04.png", C / "excerpts/x_pipeline.png",
    "No logic in the notebook. dbt builds on Polars, and the run fails if any test fails.")

# 16. break a rule
break_rule_slide()
rollback_slide()

# 17. pick your engine
engines_slide()
one("Seven engines, one lakehouse, in production", HERE / "engines.png",
    "From the lakehouse benchmark: the same pipeline, 185 GB of CSV, incremental tables, each engine with 16 GB of RAM, "
    "all through the OneLake catalog. Every dot is an engine that builds that table, every day.")
spark_dwh_slide()

# 18. when you're a team
team_slide()
two("OIDC: no secret stored anywhere", HERE / "oicd_app.png", HERE / "oicd_github.png",
    "Top: the Entra app behind the deploy. Zero client secrets, zero certificates: three federated credentials, "
    "each one trusts one GitHub repo on main, analytics-as-code among them. "
    "Bottom: all the repo keeps is the client id and the tenant id, as plain variables, not secrets. "
    "GitHub Actions asks GitHub for a short-lived token, Entra checks it came from that repo and branch. "
    "Nothing to leak, nothing to rotate.")

# 19-20. the close
monday_slide()

# 21. show me the money
money_slide()

# 22. thanks
s = prs.slides.add_slide(LAYOUT["Blank"])
text(s, "thanks", 0.9, 2.3, 7.0, 1.2, "Thank you", 54, "#1F2937", True, anchor=MSO_ANCHOR.MIDDLE)
text(s, "questions", 0.9, 3.5, 7.0, 1.0, "Questions?", 40, "#6B7280", True, anchor=MSO_ANCHOR.MIDDLE)
qr = s.shapes.add_picture(str(HERE / "shots/qr-analytics-as-code.png"), Inches(8.85), Inches(1.75), Inches(3.4), Inches(3.4))
qr.name = "qr"
text(s, "qr_t", 7.9, 5.25, 5.3, 0.7, [[("The whole setup, in one repo", "#1F2937", True)],
                                     [("github.com/djouallah/analytics-as-code", "#1D4ED8", False)]], 14, align=PP_ALIGN.CENTER)
s.notes_slide.notes_text_frame.text = "Scan it: the whole setup, dbt, tests, the Fabric CLI deploy and GitHub Actions with OIDC, in one repo."

prs.save(OUT)
print("wrote", OUT, len(prs.slides), "slides")
