# Notes for Claude

- Content lives only in `data/cv.yml`. To update the homepage or CV, edit that file
  (newest entries first) and push to `main`; the "Build site and CV" workflow regenerates
  `index.html`, `cv.html` and `assets/CV.pdf` and commits them. Never edit those three by hand.
- New publication figures go in `publication_figures/` and are referenced by `figure:`.
- Check a change locally with `python scripts/build.py --no-pdf` (validates the data and renders HTML).
- After the workflow finishes, the owner also keeps a copy of `assets/CV.pdf` as `CV.pdf`
  in their local CV folder.
- The owner also has a claude.ai artifact "Kyungwon Kim CV" (https://claude.ai/artifact/FBSqD47XhysUqVVce59iuV).
  After each CV update run `python scripts/build.py --no-pdf && python scripts/build_artifact.py`
  and republish `build/cv-artifact.html` to that URL (artifacts cannot load the live site themselves).
