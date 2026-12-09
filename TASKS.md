# Medar website — delivery roadmap

Owner-approved scope (2026-11-30): a simple, premium, trilingual corporate landing page for Medar (مِدار), not an application or a product dashboard. Domain medar.it.com is purchased but custom DNS/HTTPS is not confirmed; Vercel review deployment authorized 2026-12-09. Current products: Transity (freight/business management) and Sarrafia (website builder for exchange businesses, https://sarrafia.com/). Do not invent customers, statistics, prices, awards, contact channels, or product capabilities. Other products are not in scope.

## Working protocol
- Complete one numbered task per explicit user request. Read AGENTS.md and this file before changes. Review current main HEAD and any open branches/PRs; coordinate with other agents and do not overwrite their work.
- A task is done only after relevant tests, browser screenshots/visual review where applicable, and an evidence note with exact commands, limitations, and commit. Keep commits narrowly scoped. Never auto-start the next task.
- Design: official Medar D symbol, graphite navy #17212E; Transity B symbol #00866A. No regenerated brand marks. Use real approved brand files, no fake Sarrafia logo.
- Static HTML/CSS/JS with independent crawlable / (Dari fa-AF), /ps/ (ps-AF), /en/ (en) routes, no runtime frameworks. RTL for Dari/Pashto, LTR for English; use logical CSS. Local preview via python -m http.server 8000 --directory site.
- Owner authorized Vercel review deployment on 2026-12-09; no DNS, keys, trackers, paid dependencies, or indexing changes without separate approval. Do not link an unverified Transity domain or a nonfunctional CTA.

## Tasks (ordered)
- [x] T01 — Repository foundation and brand source: import approved website SVG assets and colors, create minimal three-language static preview, add shared CSS, README, AGENTS.md, and checks. Acceptance: all three pages load locally, correct lang/dir, language links work, no overflow at 360/768/1440px; source geometry unchanged; screenshots reviewed and documented if runner available. This is explicitly NOT the final landing design.
- [ ] T02 (IN PROGRESS) — Content and information architecture: draft native Dari, Pashto and English copy, heading structure, product cards and contact/CTA rules; review translations and avoid unverified claims. Verify Sarrafia link and Transity link status.
- [ ] T03 (IMPLEMENTED; REVIEW PENDING) — Visual design system and corporate hero: premium restrained typography, spacing, header/navigation, mobile layout, brand contrast; produce rendered screenshots in all languages and revise.
- [ ] T04 (IMPLEMENTED; REVIEW PENDING) — Products section: two clearly differentiated products, Transity official green and Sarrafia verified identity; responsive cards, real links only, no invented screenshots or stats.
- [ ] T05 (IMPLEMENTED; REVIEW PENDING) — About Medar, contact and footer: concise positioning, meaningful navigation, verified contact only, legal language without implying registered company status. No fake forms.
- [ ] T06 (IMPLEMENTED; REVIEW PENDING) — Localization polish and accessibility: native-language quality, RTL/LTR parity, keyboard navigation, focus, contrast, 200% zoom, screen reader semantics; no clipping or horizontal scrolling.
- [ ] T07 (IMPLEMENTED; REVIEW PENDING) — SEO and performance: per-language titles/descriptions, canonical/hreflang, social preview, favicon, sitemap and robots strategy; prepare future domain without publishing; optimize assets and validate structured data without fabricated facts.
- [ ] T08 (LOCAL RELEASE REVIEW PASSED; EXTERNAL ACCEPTANCE PENDING) — Final release review: actual browser visual review at desktop/tablet/mobile in 3 languages, links and accessibility checks, no console errors, local reproducibility, handoff and deployment instructions only. Owner-authorized Vercel review may be deployed; final public indexing and external acceptance remain pending.

## Evidence log
T01 foundation implemented. Offline Chromium renders: 9/9; local HTTP route/asset checks: 7/7; source symbols preserved. Browser navigation over HTTP was blocked by the execution environment, so actual click navigation remains an explicit follow-up validation gate. See docs/T01.md. T02 in progress on `agent/medar-t02-content`: trilingual copy and information architecture implemented; native review, live Sarrafia verification and browser evidence pending. See docs/T02.md. Later tasks must record exact files, checks, screenshots or limitations, and handoff notes. Update this checklist in the same commit that completes a task.

T03 implementation on `agent/medar-t03-hero` stacks on T02 draft at `5db80fa`. Offline Chromium renders and visual inspection 9/9; direct browser HTTP navigation blocked by environment. T02 acceptance still outstanding; T03 remains unchecked pending integration/review. See docs/T03.md.

T04 implementation on `agent/medar-t04-products` stacks on T03 at `e86c40c`. Offline Chromium 9/9 with product-specific assertions and screenshot review. Sarrafia external URL availability and independent native review remain pending; no Transity link or unapproved Sarrafia logo. See docs/T04.md.

T05 implementation on `agent/medar-t05-about-footer` stacks on T04 at `bdc5685`. Offline Chromium 9/9 and visual review; local HTTP route/asset checks 8/8. Direct browser HTTP navigation still blocked. No verified Medar contact channel supplied, so no contact CTA or form. See docs/T05.md.

T06 implementation on `agent/medar-t06-accessibility` stacks on T05 at `15e88cc`. Standard offline Chromium 9/9; accessibility regression 12/12 (320px and 200% root text sizing, keyboard focus, semantic roles and sampled text contrast). Actual browser zoom, screen reader, independent native Pashto review and HTTP click checks remain pending. See docs/T06.md.

T02–T06 were fast-forward integrated into main at owner request; review gates remain open. T07 implementation branches from main `b4e2787`. Local SEO builds 3 modes × 3 locales plus rejection of preview indexing; offline source render 9/9 and screenshot review. Future production indexing requires configured domain and explicit MEDAR_INDEXABLE=true. No deployment or DNS changes in T07. See docs/T07.md.

Owner feedback: corporate narrative was too sparse. T02/T05 content revision expands the three locales with a company-first narrative, product use cases, development approach and vision. Branch `agent/medar-company-content` stacks on T07; regression checks 9/9 rendering, 12/12 accessibility smoke, 3 SEO modes plus preview indexing rejection. Independent native review and owner copy approval remain pending. See docs/CONTENT-REVISION.md. T08 not started.

T08 local final review on `agent/medar-t08-release-review` at company-content base `6ae4d01`. Fixed preview-only footer marker leaking into indexable output. Re-ran source renders 9/9, accessibility 12/12, SEO three modes plus rejection, generated artifact renders/fragment activation 18/18 and local HTTP file checks 25/25 (12 preview + 13 production). All earlier acceptance gates remain documented; actual browser HTTP navigation, external link verification, live workflow and human review remain pending. No new deployment or DNS changes. See docs/T08.md.

Vercel integration (2026-12-09): owner requested direct automatic deploy on push. Preserve T07, company narrative, and T08 by integrating their existing commit chain; add repository-root Vercel configuration, shared preview builder mode and Vercel-specific smoke checks. Indexing remains off and unverified review gates remain open. See docs/VERCEL.md.


## MD-01 — Owner-directed product-led redesign (2026-12-09)
- [ ] Implemented; deployment/visual acceptance pending. One consolidated task: wider responsive layout, real section navigation, product-first hero and product cards with conceptual feature diagrams, three-language parity, refreshed about/approach/vision/footer. Official marks, two-product scope, static build and noindex review preserved. No fictional screenshots, contact or domain.
- Updated existing browser regression assertions for the intentional navigation and section-order changes; added product illustration checks. See docs/MD-01.md for verification limits.


## MD-02 — Owner-authorized portfolio expansion (2026-12-09)
- [ ] Implemented; browser and deployment acceptance pending. Add Helal (event kitchen accounting) and TrackLink (order tracking) to existing Transity/Sarrafia catalog in all locales, hero, metadata and About. Scope supersedes earlier two-product restrictions. Import exact project-owned PNGs; no private repository links or unverified public launch claims. Source evidence and test limitations: docs/MD-02.md.


## MD-03 — Owner-provided contact channels (2026-12-09)
- [ ] Implemented; browser and deployment verification pending. Replace the contact placeholder with owner-provided Facebook and WhatsApp links in all three locales; use international WhatsApp format and show the telephone number in LTR. Update the footer regression test. Preserve noindex and existing product/brand assets. Source assertions checked against all three edited pages. Local Git clone is blocked by DNS/network restrictions in this environment, so fresh browser screenshots and test execution are not claimed. External destination/account availability and Vercel deployment must be checked separately. See docs/MD-03.md.


## MD-04 — Complete light/dark appearance (2026-12-09)
- [ ] Implemented; full visual acceptance pending. Semantic palettes for every surface, hero, cards, diagrams, navigation and footer, shared theme controller, system preference by default, persistent user override, localized keyboard-accessible header toggle. Preserve official logo assets and contact/product content. Updated smoke tests and added focused theme coverage; see docs/MD-04.md for evidence and limitations.
