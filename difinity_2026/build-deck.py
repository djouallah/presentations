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


# 1. title: the template's own first slide
t = prs.slides[0]
t.shapes.title.text = "Getting Started with Python Notebooks in Microsoft Fabric"
for p in t.shapes.title.text_frame.paragraphs:
    for r in p.runs:
        r.font.size = Pt(48)
t.placeholders[1].text = "Mimoune Djouallah"

# 2. Fabric is a lakehouse: the animation
s = titled("Fabric is a lakehouse",
           "Storage is not the engine. One copy of the data in OneLake; Spark, DuckDB, Polars and Sail read and write it; "
           "the SQL endpoint and Power BI read it. Your laptop runs the same small engines. All it needs is a token.")
poster = pathlib.Path("C:/tmp/cap/frame.png")
vw, vh = 8.7, 8.7 * 9 / 16
s.shapes.add_movie(str(C / "lakehouse-animation.mp4"), Inches((13.333 - vw) / 2), Inches(TOP), Inches(vw), Inches(vh),
                   poster_frame_image=str(poster) if poster.exists() else None, mime_type="video/mp4")

# 3-5. a token is all you need, attach the catalog, query
two("A token is all you need", C / "notebooks/attach_02.png", C / "notebooks/attach_07.png",
    "Left: in Fabric, upgrade DuckDB once. Right: the token. In Fabric it is already there; anywhere else it comes from az login. "
    "The catch: from a laptop it's slow and you pay egress. Laptop for development only.")
one("Attach the catalog, show all tables", C / "notebooks/attach_09.png",
    "One ATTACH, and every table of the lakehouse is there. Friendly names work: workspace/lakehouse.Lakehouse.",
    crop_bottom=0.45)
one("Query a table", C / "notebooks/attach_11.png")

# 6. ingestion
one("Ingestion: the one place where writing code is fine", C / "notebooks/ingest_10.png",
    "Python is great at getting data in. Sail runs plain PySpark on one machine: read a CSV, write an Iceberg table.")

# 7-9. don't write code
statement([("Don't write code to transform data.", INK)])
two("Same answer: 209 lines of Python, or 5 lines of SQL", C / "excerpts/x_overkill_py.png", C / "workflow/overkill_sql.png",
    "Left: what AI happily writes when nobody limits it, here 18 lines just to divide by 12. Right: the same result in SQL. "
    "Nobody will understand the left one in a couple of months.")
statement([("With AI, the hard part is limiting yourself.", INK), ("Orchestrate SQL statements.", GREEN)])

# 10-15. the workflow
one("My workflow, 1: what I have, what I want", C / "excerpts/x_spec_want.png",
    "Start VS Code, a new folder, an agent (Copilot, Claude, whatever). Write a spec in plain English.")
one("2: the business rules", C / "excerpts/x_spec_rules.png",
    "This is the part AI doesn't know: click and collect is logged twice, test transactions have no store.")
one("3: the tests, before any SQL", C / "excerpts/x_tests.png",
    "The rules, written down as tests. You read these, not the SQL. From the spec: every transaction once; no Fulfilment rows; "
    "every sale has a store and one of the six cities; amount never negative; one row per city, category and month; "
    "the totals add up.")
two("4: the SQL, written by AI", C / "workflow/stg_sales.png", C / "workflow/sales_by_city.png",
    "Two short SELECTs. dbt runs them in order, then the tests.")
two("5: git and the Fabric CLI, from day one", C / "excerpts/x_spec_ship.png", C / "excerpts/x_fab.png",
    "Even alone: everything in git. One script deploys with the Fabric CLI: the lakehouse, the notebook, the pipeline, "
    "the files, a run and a daily schedule.")
two("A notebook launches dbt, a pipeline adds a timeout", C / "notebooks/launcher_04.png", C / "excerpts/x_pipeline.png",
    "No logic in the notebook. dbt builds on Polars, and the run fails if any test fails.")

# 16. break a rule
full(HERE / "tests/break-a-rule.png",
     "Remove the click-and-collect rule. The obvious test, unique id, still passes. Only the business-rule test fails, "
     "and dbt refuses to build the table. The wrong numbers never reach Power BI.")

# 17. pick your engine
full(HERE / "slides/pick-your-engine.png",
     "Plenty of capacity: Spark or the Warehouse, it's supported. Small capacity: DuckDB today. Polars in a couple of months. "
     "Watch Sail.")

# 18. when you're a team
one("When you're a team: GitHub, pull requests, OIDC", C / "team/oidc_workflow.png",
    "Solo, git and the Fabric CLI are enough. As a group: a pull request runs the tests, a merge deploys, "
    "and OIDC means no secret stored anywhere. analytics-as-code already works this way.")

# 19-20. the close
statement([("AI will write better code than anyone in this room.", INK)],
          "Luckily, AI doesn't understand your business. It doesn't know how to get access to the data. "
          "It doesn't know your organisation. And it doesn't know what your users actually want. Good luck with that.")
statement([("Your job isn't to write code.", INK), ("It's to understand.", GREEN)],
          "We still have a job. You don't need to be a mechanic to drive a car: VS Code, a bit of Python for authentication, "
          "and a spec. Don't trust AI, and you'll be fine. Nothing personal: in finance, the person who approves an invoice "
          "is never the person who pays it. Same with AI: the one that writes the code is not the one that signs it off.")

# 21. stop writing code
full(HERE / "slides/stop-writing-code.png", "It's 2026. Life is too short to write code. Just learn SQL. And this is what it costs me.")

# 22. thanks
statement([("Thank you", INK), ("Questions?", GREY)])

prs.save(OUT)
print("wrote", OUT, len(prs.slides), "slides")
