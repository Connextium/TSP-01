"""Publish the unchanged combined PDF and its compact Chapter 01 reader."""
from pathlib import Path
from html import escape
import argparse
import hashlib
import json
import re
import shutil
import xml.etree.ElementTree as ET
from itertools import groupby

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / 'public'
SOURCE = ROOT / 'content/reports/tokenisation-combined-edition-2.json'
HTML_SOURCE = ROOT / 'content/reports/tokenisation-combined-edition-2-html.json'
REFERENCES = ROOT / 'content/forums/eu-reference/token-framework-sources.json'
ROUTE = '/reports/tokenization/rights-lifecycle-eu-framework/'
DESTINATION = PUBLIC / ROUTE.strip('/')


def inline(value, references):
    result = escape(value, quote=False)
    def citations(match):
        identifiers = []
        for item in match[1].split(','):
            item = item.strip()
            bounds = re.fullmatch(r'R(\d{2})[\u2013-]R(\d{2})', item)
            if bounds:
                identifiers.extend(f'R{i:02}' for i in range(int(bounds[1]), int(bounds[2]) + 1))
            else:
                assert re.fullmatch(r'R\d{2}', item), item
                identifiers.append(item)
        assert all(identifier in references for identifier in identifiers)
        return ' '.join(f'<a class="forum-citation" href="#combined-ref-{identifier}" aria-label="Reference {identifier}">[{identifier}]</a>' for identifier in identifiers)
    return re.sub(r'\[(R\d{2}[^\]]*)\]', citations, result)


def paragraph(value, references, class_name=''):
    attribute = f' class="{class_name}"' if class_name else ''
    return ''.join(f'<p{attribute}>{inline(part, references)}</p>' for part in value.split('\n') if part.strip())


def table(headers, rows, references, class_name=''):
    assert all(len(row) == len(headers) for row in rows)
    head = ''.join('<th scope="col">' + inline(value, references) + '</th>' for value in headers)
    body = ''.join('<tr>' + ''.join(('<th scope="row">' if i == 0 else '<td>') + inline(value, references) + ('</th>' if i == 0 else '</td>') for i, value in enumerate(row)) + '</tr>' for row in rows)
    return f'<div class="forum-table-wrap {class_name}" tabindex="0" role="region" aria-label="{escape(headers[0] + " reference table", quote=True)}"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def flows(rows, references):
    return table(['From', 'To', 'Movement or right'], [[row['from'], row['to'], row['movement']] for row in rows], references, 'combined-flow-table')


def export_diagrams(pdf_path, sections):
    import fitz
    palette = {
        '#172b3a': '#171717', '#536b7b': '#525252', '#cbd7df': '#dedede',
        '#f5f8fa': '#ffffff', '#245bc6': '#1763b2', '#087f83': '#737373',
        '#287c45': '#404040', '#8050a5': '#1763b2', '#ab691b': '#171717',
        '#74828e': '#737373', '#eaf0f4': '#f5f5f5', '#eff4fe': '#f7f7f7',
        '#eef8f7': '#fafafa', '#eff8f0': '#f7f7f7', '#f7f2fa': '#f7f9fc',
        '#fcf5e9': '#fafafa', '#526571': '#525252'
    }
    document = fitz.open(pdf_path)
    for section in sections.values():
        figure = section.get('figure')
        if not figure:
            continue
        source_page = document[figure['sourcePage'] - 1]
        scale = source_page.rect.width / 2400
        clip = fitz.Rect(*(coordinate * scale for coordinate in figure['clip']))
        cropped = fitz.open()
        page = cropped.new_page(width=clip.width, height=clip.height)
        page.show_pdf_page(page.rect, document, figure['sourcePage'] - 1, clip=clip)
        svg = page.get_svg_image(text_as_path=True)
        for original, replacement in palette.items():
            svg = svg.replace(original, replacement)
        svg = re.sub(r'(<svg\b[^>]*\bwidth=")[^"]+', r'\g<1>' + str(figure['clip'][2] - figure['clip'][0]), svg, count=1)
        svg = re.sub(r'(<svg\b[^>]*\bheight=")[^"]+', r'\g<1>' + str(figure['clip'][3] - figure['clip'][1]), svg, count=1)
        svg = svg.replace('version="1.1"', 'version="1.1" role="img" aria-label="' + escape(figure['alt'], quote=True) + '"', 1)
        (DESTINATION / 'assets' / figure['file']).write_text(svg)


def render_section(section, references):
    if section.get('sourceRegister'):
        entries = []
        for identifier in section['sourceIds']:
            ref = references[identifier]
            entries.append(f'<li id="combined-ref-{identifier}"><span class="forum-source-id">[{identifier}]</span><div><a href="{escape(ref["url"], quote=True)}" target="_blank" rel="noopener noreferrer">{escape(ref["title"])}</a><p>{escape(ref["org"])}. {escape(ref["locator"])}</p><p class="forum-source-status">{escape(ref["status"])}</p></div></li>')
        return paragraph(section['intro'], references) + '<ol class="forum-sources">' + ''.join(entries) + '</ol>'
    result = [paragraph(section['intro'], references)]
    if figure := section.get('figure'):
        path = DESTINATION / 'assets' / figure['file']
        assert path.exists(), 'Export the diagrams first: --export-diagrams'
        ET.fromstring(path.read_text())
        url = ROUTE + 'assets/' + figure['file']
        width, height = figure['clip'][2] - figure['clip'][0], figure['clip'][3] - figure['clip'][1]
        result.append(f'<figure class="forum-figure combined-diagram"><div class="combined-diagram-scroll" tabindex="0" role="region" aria-label="{escape(figure["alt"], quote=True)}"><img src="{url}" width="{width}" height="{height}" alt="{escape(figure["alt"], quote=True)}" loading="lazy" decoding="async"></div><figcaption>{escape(figure["caption"])} <span class="combined-diagram-hint">Scroll sideways to inspect the full diagram.</span> <a href="{url}" target="_blank" rel="noopener noreferrer">Open full-size diagram</a></figcaption></figure>')
    for kind, grouped in groupby(section['blocks'], key=lambda block: block['type']):
        values = list(grouped)
        if kind in ['callout', 'stage']:
            result.append('<div class="combined-' + ('callouts' if kind == 'callout' else 'stages') + '">')
        for block in values:
            if kind in ['callout', 'stage']:
                result.append('<div class="combined-' + kind + '"><h3>' + inline(block['title'], references) + '</h3>' + paragraph(block['text'], references))
                if kind == 'stage':
                    if block['flows']:
                        result.append(flows(block['flows'], references))
                    for note in block['notes']:
                        result.append(paragraph(note['text'], references, 'combined-permission' if note.get('permission') else ''))
                result.append('</div>')
            elif kind == 'table':
                result.append(table(block['headers'], block['rows'], references))
            elif kind == 'flows':
                result.append(flows(block['rows'], references))
            elif kind == 'heading':
                result.append('<h3>' + inline(block['text'], references) + '</h3>')
            else:
                result.append(paragraph(block['text'], references))
        if kind in ['callout', 'stage']:
            result.append('</div>')
    result.append('<p class="combined-section-sources">Sources: ' + inline(' '.join('[' + identifier + ']' for identifier in section['sourceIds']), references) + '</p>')
    return ''.join(result)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--import-pdf', type=Path)
    parser.add_argument('--export-diagrams', action='store_true')
    args = parser.parse_args()
    data = json.loads(SOURCE.read_text())
    authored = json.loads(HTML_SOURCE.read_text())
    references = {ref['id']: ref for ref in json.loads(REFERENCES.read_text())}
    assert authored['sourcePdfSha256'] == data['pdfSha256']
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
    assert list(authored['sections']) == [sheet['id'] for sheet in data['contents']]
    if args.export_diagrams:
        export_diagrams(pdf_path, authored['sections'])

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
        body = render_section(authored['sections'][identifier], references)
        guide.append(f'<section id="{identifier}" class="forum-section" data-pdf-page="{page}"><h2>{escape(sheet["title"])}</h2>{body}<a class="combined-sheet-link" href="{pdf_url}#page={page}&amp;view=FitH" data-open-pdf="{page}">View sheet {page} in PDF</a></section>')

    html = f'''<!doctype html>
<html lang="en" class="forums-document"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#ffffff"><meta name="description" content="{escape(data['abstract'])}"><title>{escape(data['title'])} — TSP-01</title><link rel="stylesheet" href="/styles.css"><link rel="stylesheet" href="/forums/forums.css"><link rel="stylesheet" href="{ROUTE}reader.css"><link rel="canonical" href="https://tsp01.connextium.xyz{ROUTE}"></head>
<body class="forums-page lifecycle-illustrations-page"><a class="forum-skip" href="#forum-main">Skip to content</a>{header}
<main id="forum-main" class="forum-layout forum-report-layout combined-report" data-report-pdf="{pdf_url}" data-initial-view="reading" data-pdf-page-mode="none">
  <aside class="forum-toc" aria-label="Report contents"><a class="forum-back" href="/research/tokenization/#extensible-research-structure">Chapter 01</a><div class="forum-toc-top"><div class="forum-toc-title">Contents</div><button class="forum-toc-toggle" type="button" aria-expanded="true" aria-controls="report-contents">Show contents</button></div><div id="report-contents" class="forum-toc-links" role="navigation" aria-label="Report sections">{''.join(toc)}</div></aside>
  <div class="forum-main-content">
    <header class="forum-heading"><a class="forum-breadcrumb" href="/reports/#chapter-tokenization">Reports / Chapter 01</a><h1 class="r-title">{escape(data['title'])}</h1><p class="combined-lead">{escape(data['subtitle'])}</p><div class="forum-report-meta"><span>Visual reference</span><span>Second edition</span><span>15 sheets</span><span>EU research cut-off: 25 December 2026</span></div><div class="forum-toolbar"><div class="forum-view-switch" role="group" aria-label="Report view"><button type="button" data-view="reading" aria-pressed="true">Reading view</button><button type="button" data-view="pdf" aria-pressed="false">PDF view</button></div><div class="combined-actions"><a class="forum-button" href="{pdf_url}" download="{data['pdfName']}">Download PDF</a><a class="forum-button" href="{data['euReferenceUrl']}">EU Reference in Forums</a></div></div></header>
    <section id="pdf-view" class="forum-pdf" aria-label="Combined views PDF" hidden><p class="forum-pdf-help">Choose a sheet in Contents. <a href="{pdf_url}" target="_blank" rel="noopener noreferrer" data-pdf-open>Open PDF in a new tab</a></p><iframe title="Combined tokenisation views — second edition, 15 sheets" data-src="{pdf_url}" loading="lazy"></iframe></section>
    <article id="reading-view" class="forum-reading" aria-label="Full diagrams and worked examples"><p class="combined-guide-intro">Four practical cases connect legal rights, token movements and performance. Solid arrows show movements; dashed arrows show claims or instructions. <a href="{data['euReferenceUrl']}">Read the detailed EU Reference.</a></p>{''.join(guide)}</article>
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
