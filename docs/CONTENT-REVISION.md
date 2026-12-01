# Corporate content revision — owner feedback (2026-12-01)
Base T07 commit `3c282794d151143f6072bb61441f1f3f3e5a191a`. This is a scoped T02/T05 correction requested by the owner; T08 not started. No deployment, DNS, approved artwork or external link changes.

## Delivered
- Company-first hierarchy: hero positioning, expanded About immediately before products, more specific target audiences and product purposes, three development principles and a vision section.
- Dari, Pashto and English carry equivalent content. Existing brand assets, navigation, contact status, product count and SEO build rules retained. No invented clients, metrics, legal registration, founding date, locations, team size, features or guarantees. Development principles and vision are proposed brand positioning, not independently verified accomplishments; owner should review wording.
- Existing browser smoke assertions extended for new sections and overflow. No runtime dependencies added.

## Evidence
- Local source inputs matched T07 HTML/CSS and smoke test blobs.
- Ran `python tests/seo_smoke.py && python tests/browser_smoke.py && python tests/accessibility_smoke.py`: all passed (three SEO modes × three locales plus invalid preview indexing rejection, nine offline Chromium renders, twelve accessibility smoke cases). Reviewed montage across 360/768/1440 widths in all three languages; no visible clipping in reviewed images.
- Tested changed blobs: site/index.html 197ef8bde17689c9620799e77e80b29bd4245d56; site/ps/index.html 684c972fc5b0654b33c05ff245d64fca5400e239; site/en/index.html 6c51f69ee536260fac61345d9c4aa8f3c68e34aa; site/assets/site.css 2b006af0f21a55c25e46bcff43aae6c10da39643; tests/browser_smoke.py eff2827bcec26892346ee752fc82e485c27089b2.
- Remaining: independent native Pashto review, owner copy approval, real HTTP/navigation, actual browser zoom and screen reader, live Sarrafia and contact verification; no Lighthouse or production readiness claim.

## Handoff
Review expanded company narrative with owner, then integrate T07 and this revision in order or fast-forward all commits if owner explicitly authorizes publication. Re-run checks on deployed artifact in T08. Preserve default noindex mode until production domain and release approval are confirmed. 
