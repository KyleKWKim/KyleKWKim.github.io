# KyleKWKim.github.io

Personal academic homepage of **Kyungwon Kim**

Research Scientist, Clinical Robotics and Embodied AI Research (CREAI) Center, Samsung Medical Center (SMC)  
Ph.D., Electrical and Electronic Engineering, Yonsei University

## Links

- 🌐 **Homepage**: [https://kylekwkim.github.io](https://kylekwkim.github.io)
- 🎓 **Google Scholar**: [Kyungwon Kim](https://scholar.google.com/citations?hl=en&user=k55Y4Z4AAAAJ)
- 🏛️ **Lab (MAI-Lab)**: [Medical Artificial Intelligence Laboratory](https://www.mai-lab.net/)
- 💻 **GitHub**: [KyleKWKim](https://github.com/KyleKWKim)

## Research Interests

Medical AI, Multimodal Learning, Computer Vision, Surgical Robotics, Physical AI, World Models, Embodied Intelligence

## How this site is built

`data/cv.yml` is the single source of truth for the homepage, the web CV and the PDF CV.

| File | Role | Edit by hand? |
|---|---|---|
| `data/cv.yml` | All content: profile, news, experience, publications, awards, … | **Yes** |
| `templates/*.j2` | Layout and styling (Jinja2) | Only to change the design |
| `publication_figures/`, `logos/`, `photo.jpg` | Images referenced from `data/cv.yml` | Yes (add files) |
| `index.html`, `cv.html`, `assets/CV.pdf` | Generated output served by GitHub Pages | **No** (overwritten) |

On every push to `main` that touches `data/`, `templates/` or the build script, the
**Build site and CV** workflow (`.github/workflows/build-site.yml`) runs
`scripts/build.py`, which renders `index.html` and `cv.html` and prints `cv.html` to
`assets/CV.pdf` with headless Chromium, then commits the three files.

Local build: `pip install -r scripts/requirements.txt && python -m playwright install chromium && python scripts/build.py`
