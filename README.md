# Medar | مِدار

Corporate landing page for Medar. Products: Transity and [Sarrafia](https://sarrafia.com/). This is the foundation, not the final visual design.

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
