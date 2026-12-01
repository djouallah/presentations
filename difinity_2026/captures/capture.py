# Re-run: PYTHONPATH=<dir with imageio-ffmpeg and markdown> python capture.py  (needs playwright + its chromium)
"""Capture all the talk's material as slide-ready images and a video, into difinity_2026/captures/."""
import html, json, pathlib, re, subprocess, sys, shutil
import markdown
from pygments import highlight
from pygments.lexers import get_lexer_by_name
from pygments.formatters import HtmlFormatter
from playwright.sync_api import sync_playwright
import imageio_ffmpeg

ROOT = pathlib.Path("C:/git/presentations/difinity_2026")
OUT = ROOT / "captures"
AAC = pathlib.Path("C:/git/analytics-as-code")
STYLE = "default"
CSS = HtmlFormatter(style=STYLE).get_style_defs(".hl")

PAGE = """<!doctype html><html><head><meta charset="utf-8"><style>
body {{ margin: 0; background: #fff; font-family: "Segoe UI", sans-serif; color: #1f2937; }}
.card {{ width: 1500px; margin: 0; padding: 34px 40px; background: #fff; }}
.title {{ font-size: 26px; font-weight: 700; color: #6b7280; letter-spacing: 1px; margin-bottom: 14px; }}
.cell {{ margin-bottom: 18px; }}
.code {{ background: #f6f8fa; border: 1px solid #e5e7eb; border-radius: 10px; padding: 18px 22px; }}
.code pre, .out pre {{ margin: 0; font-family: Consolas, monospace; font-size: 24px; line-height: 1.45; white-space: pre-wrap; }}
.out {{ padding: 12px 22px 4px; }}
.out pre {{ font-size: 21px; color: #111827; }}
.md {{ font-size: 28px; line-height: 1.45; }}
.md h1 {{ font-size: 40px; margin: 0 0 12px; }} .md h2 {{ font-size: 32px; margin: 26px 0 8px; }}
.md code {{ font-family: Consolas, monospace; background: #f3f4f6; padding: 1px 6px; border-radius: 5px; font-size: 25px; }}
.md ul, .md ol {{ margin: 6px 0; }}
{css}
</style></head><body>{body}</body></html>"""


def code_html(src, lang):
    return highlight(src, get_lexer_by_name(lang), HtmlFormatter(style=STYLE, cssclass="hl", nowrap=False))


def card(title, inner, cid):
    t = f'<div class="title">{html.escape(title)}</div>' if title else ""
    return f'<div class="card" id="{cid}">{t}{inner}</div>'


def nb_cards(path, prefix):
    nb = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    cards, i = [], 0
    for c in nb["cells"]:
        src = "".join(c["source"]).strip()
        if not src:
            continue
        i += 1
        if c["cell_type"] == "markdown":
            inner = f'<div class="md">{markdown.markdown(src)}</div>'
        else:
            inner = f'<div class="code">{code_html(src, "python")}</div>'
            texts = []
            for o in c.get("outputs", []):
                if o.get("name") == "stderr":
                    continue
                t = o.get("text") or o.get("data", {}).get("text/plain")
                if t:
                    texts.append("".join(t) if isinstance(t, list) else t)
            if texts:
                inner += f'<div class="out"><pre>{html.escape("".join(texts).rstrip())}</pre></div>'
        cards.append((f"{prefix}_{i:02d}", card("", inner, f"{prefix}_{i:02d}")))
    return cards


def file_card(cid, title, path, lang, lines=None):
    text = pathlib.Path(path).read_text(encoding="utf-8")
    if lines:
        text = "\n".join(text.splitlines()[lines[0] - 1: lines[1]])
    if lang == "markdown":
        inner = f'<div class="md">{markdown.markdown(text)}</div>'
    else:
        inner = f'<div class="code">{code_html(text.rstrip(), lang)}</div>'
    return (cid, card(title, inner, cid))


def shoot(page, cards, folder):
    folder.mkdir(parents=True, exist_ok=True)
    page.set_content(PAGE.format(css=CSS, body="".join(c for _, c in cards)))
    for cid, _ in cards:
        page.locator(f"#{cid}").screenshot(path=str(folder / f"{cid}.png"))
        print("  ", folder.name, cid)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        page = b.new_page(viewport={"width": 1600, "height": 1000}, device_scale_factor=2)

        # 1. notebooks, one image per cell (code + its output)
        shoot(page, nb_cards(ROOT / "demo.ipynb", "attach"), OUT / "notebooks")
        shoot(page, nb_cards(ROOT / "ingestion.ipynb", "ingest"), OUT / "notebooks")
        shoot(page, nb_cards(ROOT / "workflow/fabric/run_stores_dbt.Notebook/notebook-content.ipynb", "launcher"), OUT / "notebooks")

        # 2. the workflow files and the overkill example
        W = ROOT / "workflow"
        shoot(page, [
            file_card("spec", "spec.md", W / "spec.md", "markdown"),
            file_card("stg_sales", "models/stg_sales.sql", W / "models/stg_sales.sql", "sql"),
            file_card("sales_by_city", "models/sales_by_city.sql", W / "models/sales_by_city.sql", "sql"),
            file_card("tests_yml", "models/schema.yml  (the tests)", W / "models/schema.yml", "yaml"),
            file_card("test_totals", "tests/totals_add_up.sql", W / "tests/totals_add_up.sql", "sql"),
            file_card("profiles", "profiles.yml", W / "profiles.yml", "yaml"),
            file_card("deploy_yml", "deploy.yml", W / "deploy.yml", "yaml"),
            file_card("deploy_ps1", "deploy.ps1  (the Fabric CLI)", W / "deploy.ps1", "powershell"),
            file_card("pipeline", "run_stores pipeline: one activity, 30 min timeout", W / "fabric/run_stores.DataPipeline/pipeline-content.json", "json"),
            file_card("overkill_sql", "energy.sql  (5 lines)", ROOT / "overkill/energy.sql", "sql"),
            file_card("overkill_python", "energy_pipeline.py  (209 lines, first 60)", ROOT / "overkill/energy_pipeline.py", "python", (1, 60)),
        ], OUT / "workflow")

        # 2b. slide-sized excerpts of the long files (real lines, picked by line number)
        def pick(cid, title, path, lang, numbers):
            src = pathlib.Path(path).read_text(encoding="utf-8").splitlines()
            tmpf = pathlib.Path(f"C:/tmp/cap/{cid}.txt")
            tmpf.write_text("\n".join(src[n - 1] for n in numbers), encoding="utf-8")
            return file_card(cid, title, tmpf, lang)
        r = lambda a, b: list(range(a, b + 1))
        run_sch = [n for n, l in enumerate((W / "deploy.ps1").read_text(encoding="utf-8").splitlines(), 1) if "run-sch" in l and "Invoke-Fab" in l]
        shoot(page, [
            pick("x_spec_want", "spec.md", W / "spec.md", "markdown", r(1, 9)),
            pick("x_spec_rules", "spec.md", W / "spec.md", "markdown", r(11, 17)),
            pick("x_spec_tests", "spec.md", W / "spec.md", "markdown", r(26, 32)),
            pick("x_spec_ship", "spec.md", W / "spec.md", "markdown", r(19, 24)),
            pick("x_tests", "models/schema.yml  (the tests)", W / "models/schema.yml", "yaml", r(15, 32)),
            pick("x_fab", "deploy.ps1  (the Fabric CLI lines)", W / "deploy.ps1", "powershell",
                 [18, 23, 33, 38] + run_sch + [run_sch[0] + 1]),
            pick("x_pipeline", "run_stores pipeline", W / "fabric/run_stores.DataPipeline/pipeline-content.json", "json", r(5, 11)),
            pick("x_overkill_py", "energy_pipeline.py  (lines 141 to 158 of 209: dividing by 12)", ROOT / "overkill/energy_pipeline.py", "python", r(141, 158)),
        ], OUT / "excerpts")

        # 3. the team setup: analytics-as-code's OIDC lines, from the repo, and its public GitHub pages
        wf = (AAC / ".github/workflows/deploy_fabric.yml").read_text(encoding="utf-8").splitlines()
        p0 = next(i for i, l in enumerate(wf) if l.startswith("permissions:"))
        p1 = next(i for i, l in enumerate(wf) if "id-token" in l) + 1
        l0 = next(i for i, l in enumerate(wf) if "uses: azure/login" in l) - 1
        l1 = next(i for i, l in enumerate(wf) if "allow-no-subscriptions" in l) + 1
        tmp = pathlib.Path("C:/tmp/cap/deploy_fabric_excerpt.yml")
        tmp.write_text("\n".join(wf[p0:p1] + ["", "    ..."] + wf[l0:l1]), encoding="utf-8")
        shoot(page, [file_card("oidc_workflow", "analytics-as-code: .github/workflows/deploy_fabric.yml (OIDC, no secret)", tmp, "yaml")], OUT / "team")
        gh = b.new_page(viewport={"width": 1400, "height": 900}, device_scale_factor=2)
        for name, url in [("pr_checks", "https://github.com/djouallah/analytics-as-code/pull/3"),
                          ("deploy_run", "https://github.com/djouallah/analytics-as-code/actions/runs/45938198739")]:
            try:
                gh.goto(url, wait_until="networkidle", timeout=60000)
                gh.screenshot(path=str(OUT / "team" / f"{name}.png"))
                print("   team", name)
            except Exception as e:
                print("   team", name, "FAILED", e)

        # 4. the lakehouse animation, recorded click by click
        vdir = pathlib.Path("C:/tmp/cap/video")
        if vdir.exists():
            shutil.rmtree(vdir)
        ctx = b.new_context(viewport={"width": 1920, "height": 1080}, record_video_dir=str(vdir),
                            record_video_size={"width": 1920, "height": 1080})
        v = ctx.new_page()
        v.goto((ROOT / "dbt-for-powerbi/lakehouse-animation.html").as_uri())
        v.wait_for_timeout(3500)                     # step 1 settles
        for _ in range(4):                           # steps 2..5
            v.keyboard.press("Space")
            v.wait_for_timeout(4500)
        v.wait_for_timeout(1500)
        webm = v.video.path()
        ctx.close()
        mp4 = OUT / "lakehouse-animation.mp4"
        subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-i", str(webm),
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-movflags", "+faststart", str(mp4)], check=True)
        print("   video", mp4.name)
        b.close()


if __name__ == "__main__":
    main()
