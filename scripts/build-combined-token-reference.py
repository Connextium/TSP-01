"""Publish the unchanged combined PDF and its compact Chapter 01 reader."""
from pathlib import Path
from html import escape
import argparse
import hashlib
import json
import re
import shutil

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / 'public'
SOURCE = ROOT / 'content/reports/tokenisation-combined-edition-2.json'
ROUTE = '/reports/tokenization/rights-lifecycle-eu-framework/'
DESTINATION = PUBLIC / ROUTE.strip('/')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--import-pdf', type=Path)
    args = parser.parse_args()
    data = json.loads(SOURCE.read_text())
    pdf_path = DESTINATION / 'assets' / data['pdfName']
    pdf_url = ROUTE + 'assets/' + data['pdfName']
    DESTINATION.mkdir(parents=True, exist_ok=True)
    if args.import_pdf:
        import fitz
        original = args.import_pdf.read_bytes()
        assert hashlib.sha256(original).hexdigest() == data['pdfSha256'], 'Unexpected source PDF'
        document = fitz.open(args.import_pdf)
        assert len(document) == data['pdfPages'] == 15
        assert [row[2] for row in document.get_toc()] == list(range(1, 16))
        pdf_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(args.import_pdf, pdf_path)
    assert hashlib.sha256(pdf_path.read_bytes()).hexdigest() == data['pdfSha256']
    assert [sheet['page'] for sheet in data['contents']] == list(range(1, 16))

    home = (PUBLIC / 'index.html').read_text()
    header = re.search(r'<header class="site-header">.*?</header>', home, re.S)[0]
    header = header.replace('<a href="/reports/">Reports</a>', '<a href="/reports/" class="reports-nav-link" aria-current="page">Reports</a>')
    footer = re.search(r'<footer class="r-footer">.*?</footer>', home, re.S)[0]
    toc, guide = [], []
    groups = {1: 'Framework and lifecycle', 6: 'EU instrument and activity maps', 8: 'Practical examples', 13: 'Evidence and sources'}
    for sheet in data['contents']:
        page, identifier = sheet['page'], sheet['id']
        if page in groups:
            toc.append(f'<div class="forum-toc-group">{groups[page]}</div>')
        toc.append(f'<a class="forum-toc-link" href="#{identifier}" data-page="{page}"><span>{escape(sheet["label"])}</span><small>{page}</small></a>')
        points = ''.join('<li>' + escape(point) + '</li>' for point in sheet['points'])
        guide.append(f'<section id="{identifier}" class="forum-section" data-pdf-page="{page}"><h2>{escape(sheet["title"])}</h2><p>{escape(sheet["summary"])}</p><ul class="combined-points">{points}</ul><a class="combined-sheet-link" href="{pdf_url}#page={page}&amp;view=FitH" data-open-pdf="{page}">View sheet {page} in PDF</a></section>')

    html = f'''<!doctype html>
<html lang="en" class="forums-document"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#f8f7f3"><meta name="description" content="{escape(data['abstract'])}"><title>{escape(data['title'])} — TSP-01</title><link rel="stylesheet" href="/styles.css"><link rel="stylesheet" href="/forums/forums.css"><link rel="stylesheet" href="{ROUTE}reader.css"><link rel="canonical" href="https://tsp01.connextium.xyz{ROUTE}"></head>
<body class="forums-page"><a class="forum-skip" href="#forum-main">Skip to content</a>{header}
<main id="forum-main" class="forum-layout forum-report-layout combined-report" data-report-pdf="{pdf_url}" data-initial-view="reading" data-pdf-page-mode="none">
  <aside class="forum-toc" aria-label="Report contents"><a class="forum-back" href="/research/tokenization/#extensible-research-structure">Chapter 01</a><div class="forum-toc-top"><div class="forum-toc-title">Contents</div><button class="forum-toc-toggle" type="button" aria-expanded="true" aria-controls="report-contents">Show contents</button></div><div id="report-contents" class="forum-toc-links" role="navigation" aria-label="PDF sheets">{''.join(toc)}</div></aside>
  <div class="forum-main-content">
    <header class="forum-heading"><a class="forum-breadcrumb" href="/reports/#chapter-tokenization">Reports / Chapter 01</a><h1 class="r-title">{escape(data['title'])}</h1><p class="combined-lead">{escape(data['subtitle'])}</p><div class="forum-report-meta"><span>Visual reference</span><span>Second edition</span><span>15 sheets</span><span>EU research cut-off: 25 December 2026</span></div><div class="forum-toolbar"><div class="forum-view-switch" role="group" aria-label="Report view"><button type="button" data-view="reading" aria-pressed="true">Reading guide</button><button type="button" data-view="pdf" aria-pressed="false">PDF view</button></div><div class="combined-actions"><a class="forum-button" href="{pdf_url}" download="{data['pdfName']}">Download PDF</a><a class="forum-button" href="{data['euReferenceUrl']}">EU Reference in Forums</a></div></div></header>
    <section id="pdf-view" class="forum-pdf" aria-label="Combined views PDF" hidden><p class="forum-pdf-help">Choose a sheet in Contents. <a href="{pdf_url}" target="_blank" rel="noopener noreferrer" data-pdf-open>Open PDF in a new tab</a></p><iframe title="Combined tokenisation views — second edition, 15 sheets" data-src="{pdf_url}" loading="lazy"></iframe></section>
    <article id="reading-view" class="forum-reading" aria-label="Guide to the 15 PDF sheets"><p class="combined-guide-intro">The guide follows the PDF sheet order. The full diagrams, numerical examples and source notes are in the PDF. <a href="{data['euReferenceUrl']}">Read the detailed EU Reference in Forums.</a></p>{''.join(guide)}</article>
  </div>
</main>{footer}<script defer src="/forums/report-reader.js"></script></body></html>'''
    (DESTINATION / 'index.html').write_text(html)

    entry = {key: data[key] for key in ['chapter', 'slug', 'title', 'subtitle', 'format', 'abstract', 'edition', 'researchCutoff', 'pdfPages', 'pdfSha256', 'euReferenceUrl', 'contents']}
    entry.update({'priority': 'Visual reference', 'workstreams': ['TRR', 'TSR', 'TLS', 'SPE', 'AFG'], 'url': ROUTE, 'pdf': pdf_url, 'sourceRegister': pdf_url + '#page=14', 'expandedSourceRegister': data['euReferenceUrl'] + '#source-register', 'placement': 'extensible-research-structure'})
    catalog_path = PUBLIC / 'data/catalog.json'
    catalog = json.loads(catalog_path.read_text())
    catalog['reports'] = [report for report in catalog['reports'] if report['url'] != ROUTE] + [entry]
    catalog_path.write_text(json.dumps(catalog, indent=2) + '\n')
    chapter_data_path = PUBLIC / 'data/reports/tokenization.json'
    chapter_data = json.loads(chapter_data_path.read_text())
    chapter_data = [report for report in chapter_data if report['slug'] != data['slug']] + [entry]
    chapter_data_path.write_text(json.dumps(chapter_data, indent=2) + '\n')

    library_path = PUBLIC / 'reports/index.html'
    library = library_path.read_text()
    if ROUTE not in library:
        search = (data['title'] + ' ' + data['abstract'] + ' ' + data['pdfName'] + ' combined views EU permissions SPV tokenization TRR TSR TLS SPE AFG').lower()
        card = f'<article class="library-report" data-report-search="{escape(search, quote=True)}"><div class="eyeb">Visual reference / 01 · Second edition</div><h4>{escape(data["title"])}</h4><p>{escape(data["abstract"])}</p><a href="{ROUTE}">Open visual reference</a></article>'
        start = library.index('<div class="library-chapter">')
        end = library.index('<div class="library-chapter">', start + 1)
        original = library[start:end]
        updated = original.replace('<div class="library-chapter">', '<div class="library-chapter" id="chapter-tokenization">', 1).replace('<span>3 reports</span>', '<span>4 reports</span>', 1)
        assert updated.endswith('</div></div>')
        updated = updated[:-12] + card + '</div></div>'
        library = library[:start] + updated + library[end:]
    library = library.replace('Twenty-two substantive studies. Nine chapters. Three domains.', 'Twenty-two studies and one visual reference. Nine chapters. Three domains.')
    library = library.replace('<strong>22</strong><span>standalone reports</span>', '<strong>23</strong><span>reports and references</span>')
    library = library.replace('id="reportCount">22 reports', 'id="reportCount">23 reports')
    library_path.write_text(library)

    chapter_path = PUBLIC / 'research/tokenization/index.html'
    chapter = chapter_path.read_text()
    if ROUTE not in chapter:
        card = f'<article class="r-card report-list-card"><div class="eyeb">01.04 · Visual reference · Second edition</div><h3>{escape(data["title"])}</h3><p>{escape(data["abstract"])}</p><a href="{ROUTE}">Open visual reference</a></article>'
        anchor = '<div class="report-future">'
        assert chapter.count(anchor) == 1
        start = chapter.index(anchor)
        end = chapter.index('</p></div>', start)
        chapter = chapter[:end + 4] + card + chapter[end + 4:]
        chapter = chapter.replace(anchor, '<div class="report-future" id="extensible-research-structure">', 1)
        chapter = chapter.replace('<div class="report-count">03<small>reports</small>', '<div class="report-count">04<small>reports</small>', 1)
        chapter = chapter.replace('Each report is a standalone study containing source-grounded findings, technical architecture, a worked case, failure analysis and testable design propositions.', 'Standalone studies and visual references cover source-grounded findings, financial structures, worked cases and failure analysis.')
    chapter_path.write_text(chapter)

    replacements = {
        'index.html': [('Read 22 detailed research reports', 'Read 23 reports and references')],
        'research/index.html': [('22 detailed reports in a separate library.', '23 reports and references in a separate library.')],
        'methodology/index.html': [('All 22 detailed reports', 'All 23 reports and references')],
        'evidence/index.html': [('Research sources linked across 22 reports.', 'Research sources for the report library.')]
    }
    for filename, pairs in replacements.items():
        path = PUBLIC / filename
        value = path.read_text()
        for before, after in pairs:
            value = value.replace(before, after)
        path.write_text(value)
    print(json.dumps({'url': ROUTE, 'sheets': 15, 'pdfSha256': data['pdfSha256'], 'reports': len(catalog['reports']), 'chapterPlacement': 'Extensible Research Structure'}))


if __name__ == '__main__':
    main()
