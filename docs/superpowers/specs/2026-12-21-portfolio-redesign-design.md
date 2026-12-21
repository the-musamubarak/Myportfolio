# Portfolio redesign: design

Status: awaiting Musa's approval

## Intent
Help Musa get hired as a data analyst. A recruiter should understand within about
30 seconds that he is an analyst worth interviewing. His edge is that he can also
build the software that collects the data.

Stated by Musa: the goal is jobs; he is primarily a data analyst who also builds
dashboards and software; the NITDA data is sample data. Everything else here is a proposal.

## Goals
- Work visible on the first screen or one short scroll away, with no tabs.
- Each main project shows question, data, method, findings and recommendation.
- CV and email always easy to reach.

## Non-goals
- Selling freelance services, a CMS, a new domain, a framework or build step.

## Anti-goals
- Any claim Musa cannot prove. Any sample data that could pass for real data.
- Looking like a template.

## Approaches
1. **Redesign in place, plain HTML/CSS (recommended).** Keeps domain, links and hosting.
   Trade-off: shared header/footer markup is repeated across a few pages.
2. **Restyle the current template.** Fastest, but keeps the tabs and template structure
   that hide the work.
3. **Rebuild in React or a site generator.** Easier to reuse parts, but adds a build
   step for a small site and does nothing for an analyst application.

## Homepage, in order
1. Header: name, Work, About, Writing, CV.
2. Intro: "Data analyst. I turn messy records into decisions, and build the tools that
   collect them." Tools: Power BI, SQL, Python, Excel. Buttons: Download CV, Email me.
3. Selected work: NITDA file tracking (sample data), SUMC system, EV range study,
   UK road accidents. Each has an image, a one-line finding and a link.
4. Experience: Aptech, NITDA (NYSC), Freelance, Zorbit Technology. Education below.
5. Certificates: only the three with verify links.
6. More work: Insurance, Supermarket, Fitness, Netflix, Spotify, Deen Companion,
   LinkRite, Universal Skill Academy, final year project.
7. Writing: the two published posts. No "coming soon" entries.
8. Contact: email, LinkedIn, phone, form. No map.

## Project pages
Four pages, one shared layout: question, data and its source, cleaning and modelling,
2-3 findings, recommendation, a code sample (SQL, DAX or Python), live dashboard or PDF.
SUMC keeps its existing case study content, restyled. Omit the code section where Musa
supplies no code; never invent it.

## NITDA rules
- Label "Sample data" on the homepage card, at the top of the page and beside figures.
- Say it is an independent demonstration, not an official NITDA product or real records.
- Remove "extracted from NITDA's internal ... system" and every similar statement.
- Contract total is NGN 4.47 trillion (4,474,621,470,401); the "4.47B" headline is wrong.
- Findings describe what the dashboard can reveal, not conclusions about the agency.
- Musa to fix in Power BI: "Files Currently Out" shows all 3,000 while 448 are returned;
  add a "Sample data" label there too.

## Content removed
"68+ projects", "98% satisfaction", and IBM/NITDA certification claims, unless Musa
supplies evidence. Testimonials, unless linkable (such as the Upwork review).

## Look
Light background, strong type, one accent colour, generous space; dashboard images carry
the colour. Works from 360px wide with no sideways scrolling. Readable contrast, visible
keyboard focus, image descriptions.

## Existing links
Published report URLs keep working: replaced reports redirect to their new project page;
Netflix, Spotify and blog pages stay, with a back link and the mobile overflow fixed.
Old #portfolio, #resume, #blog and #contact links land on the matching section.

## Clean-up
Untrack node_modules, remove unused template images, .bak files, the empty page and unused
package files. Replace the catch-all Netlify redirect with a real 404 page.
Keep the template credit in LICENSE only if any template code remains.

## Needed from Musa
CV as PDF; any SQL, DAX or Python files. The CV button stays hidden until the PDF exists.

## Done when
Every internal link works; no page scrolls sideways at 360px; the form is still detected
by Netlify; no unproven claim remains; NITDA is labelled everywhere it appears.
