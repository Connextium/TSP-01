# TSP-01 — Tokenization Structures Programme

**Live:** https://tsp01.connextium.xyz/
**Vercel project:** tsp-01 (prj_MNiKNfm01sc3SQURCcKdJWmr2oaK)
**Intended repository:** Connextium/TSP-01

This is an export of the exact live static HTML/CSS/JavaScript website. The deployed public/ directory contains the animated hero, nine chapter indexes, 22 full research reports, a combined visual reference and an eight-page Token Framework brief, ACTOR, the evidence library, methodology, styles, and research data catalogs.

## Develop and validate

Node.js 20+ is supported. Run npm run build to validate all links, report sections and navigation. To serve locally, run python3 -m http.server 8080 --directory public.

## Connect this repository to the EXISTING Vercel project

1. Create Connextium/TSP-01 on GitHub and push all files to its main branch.
2. Go to the existing Vercel project tsp-01 (not a new import), open Settings → Git → Connect Git Repository and select Connextium/TSP-01. Set main as Production Branch.
3. Keep the existing domains associated with project tsp-01. Build command: npm run build. Output directory: public. Framework: Other / no framework.
4. Check preview and production routes before enabling automatic publication on main.
5. Retain the previous direct-API deployment history for rollback.

## Layout

- public/index.html: Homepage with water-ripple hero
- public/styles.css, hero.js, report-filter.js: visual and interactive assets
- public/research/<chapter>/index.html: 9 chapter landing pages
- public/reports/<chapter>/<slug>/index.html: 24 report, brief and visual-reference pages
- public/data/catalog.json and public/data/reports/*.json: report metadata and authoring structures
- public/evidence/: evidence registry
- public/forums/: Forums landing page, EU Reference reading view and exact published PDF
- content/forums/eu-reference/: second-edition report text, references and PDF contents mapping
- public/methodology/: research methods
- scripts/validate.mjs: checks static routes, pages and content
- .github/workflows/validate.yml: checks pull requests and pushes

## Editorial limitation

This repository contains already-rendered static HTML and the source data. The research JSON is NOT compiled into HTML automatically. When adding or revising a report, update its HTML, the matching chapter index, and the report catalog together; run npm run build before committing.

Numerical scenarios are illustrative unless otherwise attributed. Research sources are selective and should be verified independently for external publication. This repository is not a live financial application.

## Forums / EU Reference

The Forums menu precedes Research across the site. `/forums/` lists the EU Reference publication at `/forums/eu-reference/token-framework/`, with a persistent contents pane, reading/PDF views and download access to the unchanged 30-page second-edition PDF.

After editing the forum Markdown or source register, regenerate its static pages with `python3 scripts/build-forum-eu-reference.py`, then run `npm run build`. The publication's 27 section-to-page mappings are recorded in `content/forums/eu-reference/token-framework-toc.json`; public metadata and the PDF checksum are in `public/data/forums.json`.

## Chapter 01 / Combined visual reference

`/reports/tokenization/rights-lifecycle-eu-framework/` opens in its complete compact HTML reading view, with eight vector diagrams, all four worked cases, native HTML flow and reference tables, left-hand navigation, an optional view of the unchanged 15-sheet combined second-edition PDF, PDF download and a link to the EU Reference in Forums. Its Chapter 01 entry is appended inside **Extensible Research Structure**, after the three existing study cards. The Reports library also lists it under Chapter 01. The page uses white surfaces and black/grey text with blue reserved for links, selection markers and diagram accents.

The publication manifest is in `content/reports/tokenisation-combined-edition-2.json`; the complete HTML content and diagram crop mappings are in `content/reports/tokenisation-combined-edition-2-html.json`. Regenerate the page and indexes with `python3 scripts/build-combined-token-reference.py`, then run `npm run build`. Use `--export-diagrams` to regenerate the monochrome/blue SVGs from the checksum-verified PDF; this needs PyMuPDF and does not modify the PDF. Visual references use sheet mappings and a PDF checksum rather than the section schema used by full research studies.

The companion page is titled **Tokenisation Cases and Lifecycle Illustrations**; its existing URL and original PDF are retained.

## Token Framework / Nine-page brief

`/reports/tokenization/eu-token-framework-brief/` is the highlighted framework entry within Chapter 01's Extensible Research Structure. It opens in the compact HTML reading view, with an optional nine-page PDF view, PDF download, page navigation and links to the full EU Reference. Each of the four numerical examples has a dedicated page. Appendix A expands 20 abbreviations in alphabetical order on page 9. The brief retains the full report's research cut-off and source IDs; the earlier eight-page PDF remains available at its original asset URL.

The authored source is `content/reports/eu-token-framework-brief.md`. Build the PDF and publication with `python3 scripts/build-eu-token-brief.py --build-pdf --pdf-output <absolute-output.pdf>`. Without `--build-pdf`, the script reuses the checked PDF to regenerate the page and catalogs. PDF generation needs ReportLab, PyMuPDF and the DejaVu fonts; the deployed static site only needs its normal Node validation command.

The brief, EU Reference and Forums landing page use `public/forums/reader-theme.css` for white surfaces, black/grey text and restrained blue links and selection markers. This palette does not change their compact typography or Contents layouts. `scripts/report_theme.py` applies the same palette to their web SVGs while preserving geometry; PDF files retain their published appearance and checksums.
