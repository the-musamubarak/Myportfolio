# Portfolio redesign implementation plan

**Goal:** Replace the tabbed vCard template with an analyst-first site.
**Architecture:** Flat static HTML pages sharing `assets/css/site.css`; `assets/js/site.js`
only sorts the hero chart and maps old hash links. Every page works without JavaScript.
**Tech stack:** HTML, CSS, vanilla JS, Netlify. Playwright for checks only.
**Spec:** docs/superpowers/specs/2026-12-21-portfolio-redesign-design.md
**Execution:** inline, in one session.

## Global constraints
- Wherever NITDA figures appear, "Sample data" appears beside them.
- Total contract value is NGN 4.47 trillion. Never "4.47B".
- None of: "68+", "98%", "IBM", "extracted from NITDA".
- No sideways page scrolling at 360px.
- One accent (#2F55D4) with amber (#B86B00) only for "needs attention" data.

## Review focus
- JavaScript off: hero chart still shows sorted, labelled data.
- Reduced motion: no animation.
- Old links (#portfolio, #resume, #blog, #contact, #about) reach a section.
- Unknown hash: page still renders. Unknown URL: a real 404.
- Long words and tables at 360px.

## Tasks
- [x] 1. `tests/check-site.js`: all checks above plus broken local links; watch it fail.
- [x] 2. `site.css`, `site.js`, `index.html`, `404.html`, `thanks.html`.
- [x] 3. `nitda-file-tracking.html`, `uk-road-accidents.html`, `ev-range-study.html`;
      restyle `case-study-sumc.html` with its content kept.
- [x] 4. Netflix, Spotify and both posts: back link, overflow at 360px.
- [x] 5. `netlify.toml` redirects and 404; untrack node_modules; remove unused files.
- [x] 6. Run checks, review screenshots on desktop and mobile, push.
