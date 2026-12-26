"""Render the nine-page EU brief and publish its static Chapter 01 reader."""
from pathlib import Path
from html import escape
import argparse
import hashlib
import json
import re
import shutil
from report_theme import monochrome_svg

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / 'public'
SOURCE = ROOT / 'content/reports/eu-token-framework-brief.md'
REFERENCES = ROOT / 'content/forums/eu-reference/token-framework-sources.json'
ROUTE = '/reports/tokenization/eu-token-framework-brief/'
DEST = PUBLIC / ROUTE.strip('/')
PDF_NAME = 'TSP_01_Token_Framework_EU_Brief_9_Pages_2026-12-25.pdf'
FULL_URL = 'https://tsp01.connextium.xyz/forums/eu-reference/token-framework/'
TITLE = 'Token Framework: Purpose, Rights, Movement and EU Permissions'
SHORT_TITLES = ['Framework and parties', 'Lifecycle and records', 'EU permissions', 'EMT supplier payment', 'Manufacturer debt', 'Gold ownership', 'SPV debt and repayment', 'Evidence, clock and sources', 'Appendix A: Abbreviations']
IDS = ['framework-and-parties', 'lifecycle-and-records', 'eu-permissions', 'emt-supplier-payment', 'manufacturer-debt', 'gold-ownership', 'spv-debt', 'evidence-and-sources', 'abbreviations']
TERMINOLOGY_SOURCES = [
    ('ESMA glossary', 'https://www.esma.europa.eu/contact-and-help/glossary'),
    ('MiCA definitions', 'https://www.esma.europa.eu/publications-and-data/interactive-single-rulebook/mica/article-3-definitions'),
    ('MiFID II definitions', 'https://www.esma.europa.eu/publications-and-data/interactive-single-rulebook/mifid-ii/article-4-definitions'),
    ('Commission payment services overview', 'https://finance.ec.europa.eu/consumer-finance-and-payments/payment-services/payment-services_en')
]


def terminology_links(pdf=False):
    attributes = 'color="#245b86"' if pdf else 'target="_blank" rel="noopener noreferrer"'
    return ' | '.join(f'<a href="{escape(url, quote=True)}" {attributes}>{escape(label)}</a>' for label, url in TERMINOLOGY_SOURCES)


def blocks(text):
    lines = text.splitlines()
    out, i = [], 0
    while i < len(lines):
        line = lines[i].strip()
        if not line:
            i += 1
            continue
        if line.startswith('{{'):
            out.append(('special', line.strip('{}')))
            i += 1
        elif line.startswith('|'):
            rows = []
            while i < len(lines) and lines[i].strip().startswith('|'):
                cells = [v.strip() for v in lines[i].strip().strip('|').split('|')]
                if not all(re.fullmatch(r':?-+:?', v) for v in cells):
                    rows.append(cells)
                i += 1
            assert all(len(row) == len(rows[0]) for row in rows)
            out.append(('table', rows))
        elif line.startswith('# '):
            out.append(('title', line[2:]))
            i += 1
        elif line.startswith('## '):
            out.append(('heading', line[3:]))
            i += 1
        else:
            values = [line]
            i += 1
            while i < len(lines) and lines[i].strip() and not lines[i].lstrip().startswith(('#', '|', '{{')):
                values.append(lines[i].strip())
                i += 1
            out.append(('paragraph', ' '.join(values)))
    return out


def inline(value, refs, pdf=False):
    result = escape(value, quote=False)
    result = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>' if pdf else r'<strong>\1</strong>', result)
    def cite(match):
        ref = refs[match[1]]
        attributes = 'color="#245b86"' if pdf else 'class="forum-citation" target="_blank" rel="noopener noreferrer"'
        return f'<a href="{escape(ref["url"], quote=True)}" {attributes}>[{match[1]}]</a>'
    return re.sub(r'\[(R\d{2})\]', cite, result)


def build_pdf(path, pages, refs):
    from reportlab.pdfgen import canvas
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.colors import HexColor, white
    from reportlab.platypus import Paragraph, Table, TableStyle, Flowable
    import fitz
    import math

    fonts = Path('/usr/share/fonts/truetype/dejavu')
    for name, filename in [('Brief', 'DejaVuSans.ttf'), ('Brief-Bold', 'DejaVuSans-Bold.ttf')]:
        pdfmetrics.registerFont(TTFont(name, str(fonts / filename)))
    pdfmetrics.registerFontFamily('Brief', normal='Brief', bold='Brief-Bold', italic='Brief', boldItalic='Brief-Bold')
    width, height = A4
    left, available = 41, width - 82
    ink, muted, blue, teal, purple = [HexColor(value) for value in ['#192f3e', '#536875', '#245b86', '#087f83', '#8050a5']]
    styles = {
        'title': ParagraphStyle('title', fontName='Brief-Bold', fontSize=18.8, leading=23, textColor=ink, spaceAfter=12),
        'heading': ParagraphStyle('heading', fontName='Brief-Bold', fontSize=11.8, leading=15.5, textColor=blue, spaceBefore=6, spaceAfter=4),
        'paragraph': ParagraphStyle('paragraph', fontName='Brief', fontSize=10.2, leading=13.4, textColor=ink, spaceAfter=6),
        'table': ParagraphStyle('table', fontName='Brief', fontSize=9.1, leading=11.7, textColor=ink),
        'th': ParagraphStyle('th', fontName='Brief-Bold', fontSize=9.1, leading=11.7, textColor=white),
        'link': ParagraphStyle('link', fontName='Brief', fontSize=9.5, leading=13, textColor=blue, spaceAfter=8)
    }
    diagram_position = []

    class SPVDiagram(Flowable):
        def __init__(self):
            Flowable.__init__(self)
            self.width, self.height = available, 135
            self.spaceBefore, self.spaceAfter = 3, 9

        def draw(self):
            c = self.canv
            x, y = c.absolutePosition(0, 0)
            diagram_position.append((c.getPageNumber(), x, y, self.width, self.height))
            box_width = 135
            xs = [0, (available - box_width) / 2, available - box_width]

            def text(x, y, value, size=8.5, color=ink, bold=False):
                c.setFillColor(color)
                c.setFont('Brief-Bold' if bold else 'Brief', size)
                c.drawCentredString(x, y, value)

            def arrow(points, color, dashed=False):
                c.saveState()
                c.setStrokeColor(color)
                c.setFillColor(color)
                c.setLineWidth(1.4)
                if dashed:
                    c.setDash(4, 3)
                p = c.beginPath()
                p.moveTo(*points[0])
                for point in points[1:]:
                    p.lineTo(*point)
                c.drawPath(p)
                c.setDash()
                tip, previous = points[-1], points[-2]
                dx, dy = tip[0] - previous[0], tip[1] - previous[1]
                length = math.hypot(dx, dy)
                ux, uy = dx / length, dy / length
                p = c.beginPath()
                p.moveTo(*tip)
                p.lineTo(tip[0] - ux * 6 - uy * 2.4, tip[1] - uy * 6 + ux * 2.4)
                p.lineTo(tip[0] - ux * 6 + uy * 2.4, tip[1] - uy * 6 - ux * 2.4)
                p.close()
                c.drawPath(p, fill=1, stroke=0)
                c.restoreState()

            for x, label, color in zip(xs, ['Noteholders', 'Finance SPV', 'OperatingCo'], [blue, purple, teal]):
                c.setStrokeColor(color)
                c.setFillColor(HexColor('#f3f7fa'))
                c.roundRect(x, 61, box_width, 41, 6, stroke=1, fill=1)
                text(x + box_width / 2, 77, label, 10, bold=True)
            for start, end, label in [(xs[0] + box_width, xs[1], 'Note claim'), (xs[1] + box_width, xs[2], 'Loan claim')]:
                arrow([(start, 82), (end, 82)], purple, True)
                text((start + end) / 2, 112, label, 8, purple)
            arrow([(xs[1] + 32, 61), (xs[1] + 32, 18), (67, 18), (67, 61)], teal)
            arrow([(xs[2] + 67, 61), (xs[2] + 67, 18), (xs[1] + 101, 18), (xs[1] + 101, 61)], teal)
            text((xs[1] + 32 + 67) / 2, 32, 'EUR1,060,000', 8, teal)
            text((xs[2] + 67 + xs[1] + 101) / 2, 32, 'EUR1,070,000', 8, teal)
            text(available / 2, 2.5, 'Dashed: creditor claims. Solid: bank-EUR repayments under full performance.', 7.6, muted)

    def make_table(rows, page_number):
        columns = len(rows[0])
        weights = {2: [.24, .76], 3: [.19, .47, .34], 6: [.23, .12, .16, .16, .17, .16]}.get(columns, [1 / columns] * columns)
        if page_number == 7 and columns == 3:
            weights = [.42, .29, .29]
        values = [[Paragraph(inline(value, refs, True), styles['th' if i == 0 else 'table']) for value in row] for i, row in enumerate(rows)]
        table = Table(values, colWidths=[available * weight for weight in weights], hAlign='LEFT')
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), ink),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [HexColor('#f1f5f8'), white]),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('GRID', (0, 0), (-1, -1), .35, HexColor('#d0dbe3')),
            ('LEFTPADDING', (0, 0), (-1, -1), 6), ('RIGHTPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 3.3), ('BOTTOMPADDING', (0, 0), (-1, -1), 3.3)
        ]))
        table.spaceBefore, table.spaceAfter = 2, 8
        return table

    path.parent.mkdir(parents=True, exist_ok=True)
    c = canvas.Canvas(str(path), pagesize=A4, pageCompression=1, invariant=1)
    c.setTitle(TITLE + ' - Nine-Page Brief')
    c.setAuthor('')
    c.setSubject('EU token framework, four practical cases, linked sources and an alphabetical abbreviations appendix; research cut-off 25 December 2026')
    measurements, overflows = [], []
    for page_number, page_blocks in enumerate(pages, 1):
        c.setFillColor(blue)
        c.setFont('Brief-Bold', 7.8)
        c.drawString(left, height - 29, 'TOKEN FRAMEWORK / PURPOSE, RIGHTS, MOVEMENT AND PERMISSIONS')
        c.setFillColor(muted)
        c.setFont('Brief', 7.8)
        c.drawRightString(width - left, height - 29, 'EU / NINE-PAGE BRIEF')
        c.setStrokeColor(HexColor('#cbd7df'))
        c.line(left, height - 39, width - left, height - 39)
        y = height - 57
        for kind, value in page_blocks:
            if kind == 'special' and value == 'SPV_DIAGRAM':
                flow = SPVDiagram()
            elif kind == 'special' and value == 'FULL_REFERENCE':
                flow = Paragraph(f'<a href="{FULL_URL}" color="#245b86"><b>Full EU Reference and 50-source register</b></a><br/>{FULL_URL}', styles['link'])
            elif kind == 'special' and value == 'ABBREVIATION_SOURCES':
                flow = Paragraph(terminology_links(pdf=True), styles['link'])
            elif kind == 'table':
                flow = make_table(value, page_number)
            else:
                flow = Paragraph(inline(value, refs, True), styles[kind])
            before, after = flow.getSpaceBefore(), flow.getSpaceAfter()
            y -= before
            _, flow_height = flow.wrap(available, height)
            if y - flow_height < 58:
                overflows.append(f'Page {page_number} overflows by {58 - (y - flow_height):.1f} pt at {kind}: {str(value)[:85]}')
            flow.drawOn(c, left, y - flow_height)
            y -= flow_height + after
            if kind == 'title':
                key = IDS[page_number - 1]
                c.bookmarkPage(key)
                c.addOutlineEntry(value, key, level=0)
        measurements.append({'page': page_number, 'contentBottom': round(y, 1), 'words': len(re.findall(r'\S+', str(page_blocks)))})
        citations = list(dict.fromkeys(re.findall(r'\[(R\d{2})\]', str(page_blocks))))
        c.setFont('Brief', 7.1)
        x, line_y = left, 40
        c.setFillColor(muted)
        c.drawString(x, line_y, 'Sources: ')
        x += pdfmetrics.stringWidth('Sources: ', 'Brief', 7.1)
        for identifier in citations:
            label = '[' + identifier + '] '
            label_width = pdfmetrics.stringWidth(label, 'Brief', 7.1)
            if x + label_width > width - left:
                x, line_y = left, line_y - 9
            c.setFillColor(blue)
            c.drawString(x, line_y, label)
            c.linkURL(refs[identifier]['url'], (x, line_y - 2, x + label_width, line_y + 8), relative=0)
            x += label_width
        c.setFillColor(muted)
        c.setFont('Brief', 7.7)
        c.drawString(left, 19, 'Research cut-off: 25 December 2026 | Condensed from the second edition')
        c.drawRightString(width - left, 19, f'{page_number} / 9')
        c.showPage()
    c.save()
    if overflows:
        print(json.dumps({'layout': measurements}))
        raise ValueError('; '.join(overflows))
    document = fitz.open(path)
    assert len(document) == 9
    assert [entry[2] for entry in document.get_toc()] == list(range(1, 10))
    assert len(diagram_position) == 1
    number, x, y, w, h = diagram_position[0]
    assert number == 7
    clip = fitz.Rect(x, height - y - h, x + w, height - y)
    cropped = fitz.open()
    sheet = cropped.new_page(width=w, height=h)
    sheet.show_pdf_page(sheet.rect, document, number - 1, clip=clip)
    assets = DEST / 'assets'
    assets.mkdir(parents=True, exist_ok=True)
    (assets / 'spv-debt-chains.svg').write_text(monochrome_svg(sheet.get_svg_image(text_as_path=True)))
    print(json.dumps({'pdf': str(path), 'pages': 9, 'layout': measurements}))


def render_html(page_blocks, refs):
    result = []
    for kind, value in page_blocks:
        if kind == 'title':
            continue
        if kind == 'heading':
            result.append('<h3>' + inline(value, refs) + '</h3>')
        elif kind == 'paragraph':
            result.append('<p>' + inline(value, refs) + '</p>')
        elif kind == 'table':
            headers = ''.join('<th scope="col">' + inline(v, refs) + '</th>' for v in value[0])
            rows = ''.join('<tr>' + ''.join('<td>' + inline(v, refs) + '</td>' for v in row) + '</tr>' for row in value[1:])
            result.append('<div class="forum-table-wrap" tabindex="0" role="region" aria-label="Brief reference table"><table><thead><tr>' + headers + '</tr></thead><tbody>' + rows + '</tbody></table></div>')
        elif value == 'SPV_DIAGRAM':
            result.append(f'<figure class="forum-figure"><img src="{ROUTE}assets/spv-debt-chains.svg" width="513" height="135" alt="Noteholder claim against Finance SPV and separate SPV loan claim against OperatingCo, with distinct bank-EUR repayments" loading="lazy"><figcaption>Separate note and loan claims; repayments differ because of costs and residual value.</figcaption></figure>')
        elif value == 'FULL_REFERENCE':
            result.append(f'<p><a href="{FULL_URL}#source-register">Full EU Reference and 50-source register</a></p>')
        elif value == 'ABBREVIATION_SOURCES':
            result.append('<p>' + terminology_links() + '</p>')
    return ''.join(result)


def publish_pages(pages, refs):
    svg_path = DEST / 'assets/spv-debt-chains.svg'
    svg_path.write_text(monochrome_svg(svg_path.read_text()))
    pdf_path = DEST / 'assets' / PDF_NAME
    assert pdf_path.exists()
    digest = hashlib.sha256(pdf_path.read_bytes()).hexdigest()
    pdf_url = ROUTE + 'assets/' + PDF_NAME
    home = (PUBLIC / 'index.html').read_text()
    header = re.search(r'<header class="site-header">.*?</header>', home, re.S)[0].replace('<a href="/reports/">Reports</a>', '<a href="/reports/" class="reports-nav-link" aria-current="page">Reports</a>')
    footer = re.search(r'<footer class="r-footer">.*?</footer>', home, re.S)[0]
    contents = [{'id': IDS[i], 'page': i + 1, 'label': SHORT_TITLES[i], 'title': page[0][1]} for i, page in enumerate(pages)]
    toc = ''.join(f'<a class="forum-toc-link" href="#{item["id"]}" data-page="{item["page"]}"><span>{escape(item["label"])}</span><small>{item["page"]}</small></a>' for item in contents)
    reading = ''.join(f'<section id="{item["id"]}" class="forum-section" data-pdf-page="{item["page"]}"><h2>{escape(item["title"])}</h2>{render_html(page, refs)}</section>' for item, page in zip(contents, pages))
    abstract = 'An nine-page EU token framework covering economic purpose, holder rights, issuer and obligor roles, lifecycle movements, activity permissions and evidence. Four worked cases illustrate EMT supplier payments, manufacturer debt, gold ownership and SPV debt. An alphabetical appendix expands 20 abbreviations.'
    html = f'''<!doctype html>
<html lang="en" class="forums-document"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#ffffff"><meta name="description" content="{escape(abstract)}"><title>{escape(TITLE)} - Nine-Page Brief</title><link rel="stylesheet" href="/styles.css"><link rel="stylesheet" href="/forums/forums.css"><link rel="stylesheet" href="/reports/tokenization/rights-lifecycle-eu-framework/reader.css"><link rel="stylesheet" href="/forums/reader-theme.css"><link rel="canonical" href="https://tsp01.connextium.xyz{ROUTE}"></head>
<body class="forums-page token-report-theme"><a class="forum-skip" href="#forum-main">Skip to content</a>{header}<main id="forum-main" class="forum-layout forum-report-layout combined-report" data-report-pdf="{pdf_url}" data-initial-view="reading" data-pdf-page-mode="none"><aside class="forum-toc" aria-label="Report contents"><a class="forum-back" href="/research/tokenization/#extensible-research-structure">Chapter 01</a><div class="forum-toc-top"><div class="forum-toc-title">Contents</div><button class="forum-toc-toggle" type="button" aria-expanded="true" aria-controls="report-contents">Show contents</button></div><div id="report-contents" class="forum-toc-links" role="navigation" aria-label="Brief sections">{toc}</div></aside><div class="forum-main-content"><header class="forum-heading"><a class="forum-breadcrumb" href="/reports/#chapter-tokenization">Reports / Chapter 01</a><h1 class="r-title">{escape(TITLE)}</h1><p class="combined-lead">Nine-page brief with four practical examples.</p><div class="forum-report-meta"><span>Brief edition</span><span>9 pages</span><span>Based on the EU Reference's second edition</span><span>Research cut-off: 25 December 2026</span></div><div class="forum-toolbar"><div class="forum-view-switch" role="group" aria-label="Report view"><button type="button" data-view="reading" aria-pressed="true">Reading view</button><button type="button" data-view="pdf" aria-pressed="false">PDF view</button></div><div class="combined-actions"><a class="forum-button" href="{pdf_url}" download="{PDF_NAME}">Download PDF</a><a class="forum-button" href="/forums/eu-reference/token-framework/">Full EU Reference</a></div></div></header><section id="pdf-view" class="forum-pdf" aria-label="Nine-page brief PDF" hidden><p class="forum-pdf-help">Choose a page in Contents. <a href="{pdf_url}" target="_blank" rel="noopener noreferrer" data-pdf-open>Open PDF in a new tab</a></p><iframe title="EU Token Framework - nine-page brief" data-src="{pdf_url}" loading="lazy"></iframe></section><article id="reading-view" class="forum-reading" aria-label="Nine-page brief reading view">{reading}<p><a href="/reports/tokenization/rights-lifecycle-eu-framework/">Tokenisation Cases and Lifecycle Illustrations: the 15-sheet visual companion.</a></p></article></div></main>{footer}<script defer src="/forums/report-reader.js"></script></body></html>'''
    (DEST / 'index.html').write_text(html)
    entry = {'chapter': 'tokenization', 'slug': 'eu-token-framework-brief', 'title': TITLE, 'subtitle': 'Nine-page EU brief with four practical examples', 'abstract': abstract, 'priority': 'Brief edition', 'format': 'brief', 'pdfPages': 9, 'pdfSha256': digest, 'pdf': pdf_url, 'researchCutoff': '2026-12-25', 'sourceEdition': 2, 'sourceUrl': '/forums/eu-reference/token-framework/', 'euReferenceUrl': '/forums/eu-reference/token-framework/', 'url': ROUTE, 'placement': 'extensible-research-structure', 'workstreams': ['TRR', 'TSR', 'TLS', 'SPE', 'AFG'], 'contents': contents}
    catalog_path = PUBLIC / 'data/catalog.json'
    catalog = json.loads(catalog_path.read_text())
    catalog['reports'] = [r for r in catalog['reports'] if r['url'] != ROUTE] + [entry]
    catalog_path.write_text(json.dumps(catalog, indent=2) + '\n')
    chapter_path = PUBLIC / 'data/reports/tokenization.json'
    chapter_data = json.loads(chapter_path.read_text())
    chapter_data = [r for r in chapter_data if r['slug'] != entry['slug']] + [entry]
    chapter_path.write_text(json.dumps(chapter_data, indent=2) + '\n')
    (ROOT / 'content/reports/eu-token-framework-brief.json').write_text(json.dumps(entry, indent=2) + '\n')

    chapter_path = PUBLIC / 'research/tokenization/index.html'
    chapter = chapter_path.read_text()
    card = f'<article class="r-card report-list-card token-framework-featured"><div class="eyeb">Focus subject · Token framework · Nine-page brief</div><h3>{escape(TITLE)}</h3><p>{escape(abstract)}</p><a href="{ROUTE}">Read the Token Framework brief</a></article>'
    if ROUTE not in chapter:
        start = chapter.index('id="extensible-research-structure"')
        end = chapter.index('</p>', start) + 4
        chapter = chapter[:end] + card + chapter[end:]
        chapter = chapter.replace('<div class="report-count">04<small>reports</small>', '<div class="report-count">05<small>reports</small>')
        chapter = chapter.replace('Standalone studies and visual references cover', 'Standalone studies, brief editions and visual references cover')
        chapter = chapter.replace('</head>', '<style>.token-framework-featured{border-left:3px solid #245b86;background:#f2f6f8;margin-bottom:18px}.token-framework-featured .eyeb{color:#245b86}</style></head>', 1)
    else:
        chapter, replaced = re.subn(r'<article class="r-card report-list-card token-framework-featured">.*?</article>', lambda match: card, chapter, count=1, flags=re.S)
        assert replaced == 1, 'Expected the existing featured Token Framework card'
    chapter = chapter.replace('01.05 · Token framework · Nine-page brief', 'Focus subject · Token framework · Nine-page brief')
    chapter_path.write_text(chapter)
    library_path = PUBLIC / 'reports/index.html'
    library = library_path.read_text()
    search = escape((TITLE + ' ' + abstract + ' token framework brief 9 pages EMT manufacturer gold SPV EU permissions abbreviations appendix').lower(), quote=True)
    card = f'<article class="library-report" data-report-search="{search}"><div class="eyeb">Brief edition / 01 · 9 pages</div><h4>{escape(TITLE)}</h4><p>{escape(abstract)}</p><a href="{ROUTE}">Read the Token Framework brief</a></article>'
    if ROUTE not in library:
        start = library.index('<div class="library-chapter" id="chapter-tokenization">')
        end = library.index('<div class="library-chapter">', start + 1)
        current = library[start:end]
        assert current.endswith('</div></div>')
        current = current[:-12] + card + '</div></div>'
        current = current.replace('<span>4 reports</span>', '<span>5 reports</span>', 1)
        library = library[:start] + current + library[end:]
    else:
        matches = [match for match in re.finditer(r'<article class="library-report".*?</article>', library, flags=re.S) if f'href="{ROUTE}"' in match[0]]
        assert len(matches) == 1, 'Expected the existing Reports library brief card'
        match = matches[0]
        library = library[:match.start()] + card + library[match.end():]
    library = library.replace('Twenty-two studies and one visual reference. Nine chapters. Three domains.', 'Research studies, visual references and concise editions across nine chapters and three domains.')
    library = library.replace('<strong>23</strong><span>reports and references</span>', '<strong>24</strong><span>reports and references</span>').replace('id="reportCount">23 reports', 'id="reportCount">24 reports')
    library_path.write_text(library)
    for name in ['index.html', 'research/index.html', 'methodology/index.html']:
        p = PUBLIC / name
        p.write_text(p.read_text().replace('23 reports and references', '24 reports and references'))
    print(json.dumps({'url': ROUTE, 'pages': 9, 'sha256': digest, 'reports': len(catalog['reports'])}))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--build-pdf', action='store_true')
    parser.add_argument('--pdf-output', type=Path)
    args = parser.parse_args()
    refs = {r['id']: r for r in json.loads(REFERENCES.read_text())}
    text = SOURCE.read_text()
    assert set(re.findall(r'\[(R\d{2})\]', text)).issubset(refs)
    pages = [blocks(part) for part in text.split('<!-- PAGE -->')]
    assert len(pages) == 9 and all(p[0][0] == 'title' for p in pages)
    DEST.mkdir(parents=True, exist_ok=True)
    if args.build_pdf:
        output = args.pdf_output or ROOT / 'output/pdf' / PDF_NAME
        build_pdf(output, pages, refs)
        shutil.copyfile(output, DEST / 'assets' / PDF_NAME)
    publish_pages(pages, refs)


if __name__ == '__main__':
    main()
