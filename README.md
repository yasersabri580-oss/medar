# Medar | مِدار

Corporate landing page for Medar. Products: Transity, [Sarrafia](https://sarrafia.com/), Helal and TrackLink. Helal online functionality remains in development; TrackLink public deployment has not been independently verified. Trilingual static release candidate; see docs/T08.md for outstanding release gates.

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

Read AGENTS.md and TASKS.md before changes. Future custom domain: medar.it.com; no DNS changes are required for Vercel review.

## Pages build and SEO (T07)
Source HTML is a local preview. The Pages workflow publishes only `site/` through `scripts/build_pages.py` with base URL from configure-pages. Preview uses noindex,follow; crawlers must be allowed to read that meta tag. To test locally: `python tests/seo_smoke.py`. To build the temporary Pages artifact: `python scripts/build_pages.py --base-url https://yasersabri580-oss.github.io/medar`. Do not publish `_pages/` manually. Only after domain and HTTPS are confirmed and owner approves release, set the repository Actions variable `MEDAR_INDEXABLE=true` and run workflow on main. Indexable builds reject any base other than https://medar.it.com. See docs/T07.md. No DNS change in T07.

## Final release checks (T08)
From the repository root, with the existing Playwright/Chromium developer setup, run `python tests/seo_smoke.py`, `python tests/browser_smoke.py`, `python tests/accessibility_smoke.py`, and `python tests/release_smoke.py`. The last script builds both artifacts in temporary directories, tests real local HTTP responses, and renders generated pages offline with embedded CSS/SVG; it does not deploy. Screenshots are saved under `screenshots/release/`. Real browser HTTP navigation, screen reader and live domain checks remain separate. See docs/T08.md for release/rollback instructions.

## Vercel — automatic review deployment
The owner authorized deployment of the release candidate on 2026-12-09. Import this repository using the default repository root and production branch `main`; the committed `vercel.json` selects Other, skips dependency installation, runs the stdlib Python SEO and Vercel smoke checks, and publishes only `_vercel/`. No secrets, API, database, external dependencies or manual build settings are required. A push to the connected production branch triggers Vercel deployment. Existing GitHub Pages workflow remains intact.

The review artifact supports /, /ps/, /en/ with trailing slashes, removes the local-preview footer marker, and emits noindex,follow even if the Vercel dashboard calls it Production. Open Graph absolute URLs use the Vercel system hostname when available; otherwise URL-dependent tags are omitted. Custom domain, HTTPS and owner release/indexing approval are still separate. No DNS changes. To check locally: `python3 tests/seo_smoke.py && python3 tests/vercel_smoke.py`; build: `python3 scripts/build_pages.py --vercel --out _vercel`. Check actual Vercel deployment status and visit all three routes after the push.
