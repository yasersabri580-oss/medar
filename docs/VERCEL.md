# Vercel review deployment — 2026-12-09

Owner explicitly requested completing the remaining repository work and pushing to the already-connected Vercel project. Main was b4e2787a5b764588ddbe53179a4dd6bef5689c66; the T08 release candidate 93f50162b7fb7d54864133088c6035aca1a14764 was verified ahead by 3 commits and behind by 0. This integration preserves all three commits rather than recreating them.

- Root vercel.json configures a static build without dependency installation; the output is _vercel, never the repository root.
- Reuses the Pages generator, accepts only validated Vercel hosts or the approved custom domain for social metadata, and supports missing environment variables without inventing URLs. Vercel review always remains noindex,follow. No sitemap or canonical for unapproved domains. Local-preview marker removed in Vercel output.
- Existing Pages behavior and approved SVGs are unchanged. No DNS or Vercel dashboard configuration was changed.
- Automated checks: existing SEO smoke plus new Vercel smoke (5 environment scenarios x 3 locales and rejection of indexing) run in Vercel's build command. Historical T08 evidence is in docs/T08.md, not a new run. Local clone could not resolve github.com in the current environment; fresh Chromium screenshots and Python test execution could not be verified locally before publication. Inspect the Vercel build status and live site after push; do not treat unexecuted checks as passed.
- Remaining gates: actual browser review of the Vercel site, native Pashto review, real screen reader/browser zoom/physical devices, Sarrafia availability, contact channel and final custom domain/indexing authorization. No claims of completed external acceptance.
