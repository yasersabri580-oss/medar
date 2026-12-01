# Medar | مِدار

Corporate landing page for Medar. Products: Transity and [Sarrafia](https://sarrafia.com/). Trilingual static release candidate; see docs/T08.md for outstanding release gates.

## Local development
No runtime dependencies or build step. From the repository root:
```sh
python -m http.server 8000 --directory site
```
Open http://localhost:8000/ (Dari), /ps/ (Pashto), /en/ (English).

## Visual smoke test
Install Python Playwright in a development environment and install Chromium if needed:
```sh
python -m pip install playwright
python -m playwright install chromium
python tests/browser_smoke.py
```
Offline browser screenshots are written to screenshots/. This test verifies rendering, not actual HTTP link navigation. See docs/T01.md for validation and limitations.

Read AGENTS.md and TASKS.md before changes. Future domain: medar.it.com; no deployment or DNS changes in this task.

## Pages build and SEO (T07)
Source HTML is a local preview. The Pages workflow publishes only `site/` through `scripts/build_pages.py` with base URL from configure-pages. Preview uses noindex,follow; crawlers must be allowed to read that meta tag. To test locally: `python tests/seo_smoke.py`. To build the temporary Pages artifact: `python scripts/build_pages.py --base-url https://yasersabri580-oss.github.io/medar`. Do not publish `_pages/` manually. Only after domain and HTTPS are confirmed and owner approves release, set the repository Actions variable `MEDAR_INDEXABLE=true` and run workflow on main. Indexable builds reject any base other than https://medar.it.com. See docs/T07.md. No DNS change in T07.

## Final release checks (T08)
From the repository root, with the existing Playwright/Chromium developer setup, run `python tests/seo_smoke.py`, `python tests/browser_smoke.py`, `python tests/accessibility_smoke.py`, and `python tests/release_smoke.py`. The last script builds both artifacts in temporary directories, tests real local HTTP responses, and renders generated pages offline with embedded CSS/SVG; it does not deploy. Screenshots are saved under `screenshots/release/`. Real browser HTTP navigation, screen reader and live domain checks remain separate. See docs/T08.md for release/rollback instructions.
