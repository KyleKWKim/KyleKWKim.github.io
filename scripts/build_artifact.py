"""Turn the generated cv.html into a self-contained page for the claude.ai CV artifact.

    python scripts/build.py --no-pdf && python scripts/build_artifact.py

Writes build/cv-artifact.html (git-ignored). Claude republishes that file to the
project's "Kyungwon Kim CV" artifact after each CV update, because an artifact page
cannot load kylekwkim.github.io itself (no iframes or cross-site fetches).
"""
import datetime as dt
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "cv.html"
OUT = ROOT / "build" / "cv-artifact.html"
SITE = "https://kylekwkim.github.io"

html = SRC.read_text(encoding="utf-8")
fonts = re.search(r'<link href="https://fonts.googleapis.com/css2[^>]*>', html).group(0)
style = re.search(r"<style>(.*?)</style>", html, re.S).group(1)
main = re.search(r'<main class="page">.*?</main>', html, re.S).group(0)
main = re.sub(r'<i class="fa[^"]*"></i>', "", main)  # Font Awesome cannot load in artifacts
main = main.replace('href="./', f'href="{SITE}/').replace('href="assets/', f'href="{SITE}/assets/')

dark = re.search(r'\[data-theme="dark"\] \{(.*?)\}', style, re.S).group(1)
kst = dt.timezone(dt.timedelta(hours=9))
built = dt.datetime.now(kst).strftime("%Y-%m-%d %H:%M KST")

extra = f"""
    :root {{ color-scheme: light dark; }}
    :root[data-theme="light"] {{ color-scheme: light; }}
    :root[data-theme="dark"] {{ color-scheme: dark; }}
    @media (prefers-color-scheme: dark) {{ :root:not([data-theme="light"]) {{{dark}}} }}
    html, body {{ background: var(--bg-primary); }}
    .bar {{ max-width: 860px; margin: 1.25rem auto 0; padding: 0 max(16px, env(safe-area-inset-left, 0px));
      display: flex; flex-wrap: wrap; gap: 0.5rem 1.25rem; align-items: center; justify-content: space-between;
      font-family: var(--font-display); font-size: 0.85rem; color: var(--text-secondary); }}
    .bar nav {{ display: flex; flex-wrap: wrap; gap: 0.5rem 1rem; }}
    .bar a {{ color: var(--accent); border-bottom: 1px solid currentColor; }}
    .page {{ margin-top: 1rem; }}
    .contact span {{ white-space: nowrap; }}
    @media (max-width: 700px) {{ .page {{ padding-left: max(16px, env(safe-area-inset-left, 0px)); padding-right: max(16px, env(safe-area-inset-right, 0px)); }} }}
"""

page = f"""<title>Kyungwon Kim CV</title>
<meta name="claude:viewport-fit-sides" content="cover">
{fonts}
<style>{style}{extra}</style>
<div class="bar">
  <span>Built from data/cv.yml · {built}</span>
  <nav><a href="{SITE}">Homepage</a><a href="{SITE}/cv.html">Web CV</a><a href="{SITE}/assets/CV.pdf">CV.pdf</a></nav>
</div>
{main}
"""
OUT.parent.mkdir(exist_ok=True)
OUT.write_text(page, encoding="utf-8")
print(f"Wrote {OUT.relative_to(ROOT)}")
