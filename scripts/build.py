"""Build the site from the single source of truth (data/cv.yml).

    python scripts/build.py            # index.html + cv.html + assets/CV.pdf
    python scripts/build.py --no-pdf   # HTML only

Runs in .github/workflows/build-site.yml on every push to main that touches
data/, templates/ or scripts/. Needs: jinja2, pyyaml, playwright (+ chromium).
Set CHROMIUM_PATH to use an existing Chromium binary instead of Playwright's.
"""
import argparse
import datetime as dt
import os
import pathlib
import sys

import yaml
from jinja2 import ChainableUndefined, Environment, FileSystemLoader

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "cv.yml"
PAGES = {"index.html.j2": "index.html", "cv.html.j2": "cv.html"}
PDF_OUT = ROOT / "assets" / "CV.pdf"
REQUIRED = ["profile", "bio", "experience", "education", "publications", "awards"]
NAV = [
    ("news", "News"), ("experience", "Experience"), ("publications", "Publications"),
    ("research", "Research"), ("awards", "Awards"), ("education", "Education"),
    ("contact", "Contact"),
]


def load_data():
    data = yaml.safe_load(DATA.read_text(encoding="utf-8"))
    missing = [k for k in REQUIRED if k not in data]
    if missing:
        sys.exit(f"data/cv.yml is missing required sections: {missing}")
    for i, p in enumerate(data["publications"], 1):
        for k in ("title", "authors", "venue", "year"):
            if not p.get(k):
                sys.exit(f"publication #{i} is missing '{k}'")
        fig = p.get("figure")
        if fig and not (ROOT / fig).exists():
            sys.exit(f"publication #{i}: figure not found: {fig}")
    for c in data.get("research_cards", []):
        for logo in c.get("logos", []):
            if logo not in data.get("logos", {}):
                sys.exit(f"research card '{c['title']}': unknown logo key '{logo}'")
    return data


def render_html(data):
    env = Environment(
        loader=FileSystemLoader(ROOT / "templates"),
        autoescape=False,  # data/cv.yml strings may hold inline HTML such as <strong>
        undefined=ChainableUndefined,  # optional fields may be left out
        keep_trailing_newline=True,
    )
    kst = dt.timezone(dt.timedelta(hours=9))
    ctx = dict(data, nav=NAV, build_date=dt.datetime.now(kst).strftime("%B %-d, %Y"))
    for tpl, out in PAGES.items():
        (ROOT / out).write_text(env.get_template(tpl).render(**ctx), encoding="utf-8")
        print(f"Wrote {out}", file=sys.stderr)


def render_pdf(name):
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        exe = os.environ.get("CHROMIUM_PATH")
        browser = p.chromium.launch(executable_path=exe) if exe else p.chromium.launch()
        page = browser.new_page()
        # Skip analytics so PDF builds are not counted as page views
        page.route("**/*googletagmanager.com/**", lambda route: route.abort())
        page.goto((ROOT / "cv.html").as_uri(), wait_until="networkidle")
        page.evaluate("document.fonts.ready")
        page.emulate_media(media="print")
        PDF_OUT.parent.mkdir(exist_ok=True)
        page.pdf(
            path=str(PDF_OUT),
            format="A4",
            print_background=True,
            prefer_css_page_size=True,
            display_header_footer=True,
            header_template="<span></span>",
            footer_template=(
                '<div style="width:100%;font-size:7pt;font-family:monospace;color:#999;'
                f'text-align:center;">{name} · Curriculum Vitae · '
                '<span class="pageNumber"></span> / <span class="totalPages"></span></div>'
            ),
        )
        browser.close()
    print(f"Wrote {PDF_OUT.relative_to(ROOT)} ({PDF_OUT.stat().st_size} bytes)", file=sys.stderr)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--no-pdf", action="store_true", help="render HTML only")
    args = ap.parse_args()
    data = load_data()
    render_html(data)
    if not args.no_pdf:
        render_pdf(data["profile"]["name"])
