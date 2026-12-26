"""Publish the EU reference's authored text and exact PDF as static forum pages."""
from pathlib import Path
from html import escape
import json
import re
import shutil
import hashlib
import argparse
import xml.etree.ElementTree as ET
from report_theme import monochrome_svg

ROOT=Path(__file__).resolve().parents[1]
PUBLIC=ROOT/'public'
REPORT_ROUTE='/forums/eu-reference/token-framework/'
PDF_NAME='TSP_01_Token_Framework_EU_Research_Report_2026-12-25_Edition_2.pdf'
ASSETS=PUBLIC/'forums/eu-reference/token-framework/assets'
CONTENT=ROOT/'content/forums/eu-reference'
SOURCE=CONTENT/'token-framework-edition-2.md'
REFERENCES=CONTENT/'token-framework-sources.json'

def inline(value):
    result=escape(value,quote=False)
    result=re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',result)
    return re.sub(r'\[(R\d{2})\]',lambda m:f'<a class="forum-citation" href="#ref-{m[1]}" aria-label="Reference {m[1]}">[{m[1]}]</a>',result)

def render_markdown(text):
    lines=text.splitlines();out=[];i=0
    while i<len(lines):
        line=lines[i].strip()
        if not line:i+=1;continue
        if line.startswith('<!--'):i+=1;continue
        if line.startswith('{{'):
            key=line.strip('{}')
            figures={
              'ROLE_DIAGRAM':('claims-and-custody.svg','Illustrative EMT claims and custody relationships','The holder’s issuer claim, the issuer’s bank-account claim and optional token custody are separate relationships.'),
              'CLASSIFICATION_DIAGRAM':('eu-instrument-classification.svg','EU instrument classification sequence','Financial instruments, deposits and other exclusions are considered before the MiCA categories.'),
              'SPV_DIAGRAM':('spv-obligation-chains.svg','SPV note and underlying loan claims, with bank-EUR repayment flows','The SPV owes the notes while OperatingCo owes the separate loan. Full-performance repayments differ because of fees and residual value.')}
            name,alt,caption=figures[key]
            svg=ET.fromstring((ASSETS/name).read_text())
            width=round(float(re.match(r'[\d.]+',svg.attrib['width'])[0]))
            height=round(float(re.match(r'[\d.]+',svg.attrib['height'])[0]))
            out.append(f'<figure class="forum-figure"><img src="{REPORT_ROUTE}assets/{name}" width="{width}" height="{height}" alt="{escape(alt)}" loading="lazy"><figcaption>{escape(caption)}</figcaption></figure>')
            i+=1;continue
        if line.startswith('|'):
            rows=[]
            while i<len(lines) and lines[i].strip().startswith('|'):
                row=[x.strip() for x in lines[i].strip().strip('|').split('|')]
                if not all(re.fullmatch(r':?-+:?',c or '-') for c in row):rows.append(row)
                i+=1
            headers=''.join(f'<th scope="col">{inline(v)}</th>' for v in rows[0])
            body=''.join('<tr>'+''.join(f'<td>{inline(v)}</td>' for v in row)+'</tr>' for row in rows[1:])
            out.append(f'<div class="forum-table-wrap" tabindex="0" role="region" aria-label="Reference table"><table><thead><tr>{headers}</tr></thead><tbody>{body}</tbody></table></div>')
            continue
        if line.startswith('## '):out.append(f'<h3>{inline(line[3:])}</h3>');i+=1;continue
        if line.startswith('# '):i+=1;continue
        values=[line];i+=1
        while i<len(lines) and lines[i].strip() and not lines[i].lstrip().startswith(('#','|','<!--','{{')):
            values.append(lines[i].strip());i+=1
        out.append('<p>'+inline(' '.join(values))+'</p>')
    return '\n'.join(out)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--import-from',type=Path)
    args=parser.parse_args()
    if args.import_from:
        import fitz
        origin=args.import_from
        CONTENT.mkdir(parents=True,exist_ok=True);ASSETS.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(origin/'token_framework_eu_report_edition2.md',SOURCE)
        shutil.copyfile(origin/'token_framework_eu_report_edition2_sources.json',REFERENCES)
        pdf_source=origin/'output/pdf'/PDF_NAME
        shutil.copyfile(pdf_source,ASSETS/PDF_NAME)
        assert hashlib.sha256(pdf_source.read_bytes()).digest()==hashlib.sha256((ASSETS/PDF_NAME).read_bytes()).digest()
        doc=fitz.open(pdf_source)
        assert len(doc)==30
        (CONTENT/'token-framework-toc.json').write_text(json.dumps(doc.get_toc(),indent=2))
        for index,start,end,filename,description in [
            (5,'Illustrative EMT claims and custody','Illustrative EMT account-claim arrangement.','claims-and-custody.svg','Separate EMT redemption, bank-account and optional custody relationships'),
            (9,'Financial instrument, deposit or other MiCA exclusion?','Screening sequence only.','eu-instrument-classification.svg','EU instrument classification before the MiCA service analysis'),
            (21,'Two contracts and two repayment legs','Dashed: separate creditor claims.','spv-obligation-chains.svg','SPV issuer and borrower claims with distinct bank-EUR repayment flows')]:
            p=doc[index]
            y0=p.search_for(start)[0].y0-5
            if filename=='eu-instrument-classification.svg':y0-=19
            y1=p.search_for(end)[0].y0-6
            box=fitz.Rect(43,y0,p.rect.width-43,y1)
            crop=fitz.open();sheet=crop.new_page(width=box.width,height=box.height)
            sheet.show_pdf_page(sheet.rect,doc,index,clip=box)
            svg=sheet.get_svg_image(text_as_path=True)
            svg=svg.replace('version="1.1"',f'version="1.1" role="img" aria-label="{escape(description)}"',1)
            (ASSETS/filename).write_text(monochrome_svg(svg))

    for filename in ['claims-and-custody.svg', 'eu-instrument-classification.svg', 'spv-obligation-chains.svg']:
        path = ASSETS / filename
        path.write_text(monochrome_svg(path.read_text()))

    home=(PUBLIC/'index.html').read_text()
    header=re.search(r'<header class="site-header">.*?</header>',home,re.S)[0]
    footer=re.search(r'<footer class="r-footer">.*?</footer>',home,re.S)[0]
    header=header.replace('<div class="nav" role="navigation" aria-label="Research site">',
                          '<div class="nav" role="navigation" aria-label="Research site"><a href="/forums/" class="forums-nav-link" aria-current="page">Forums</a>') if 'href="/forums/"' not in header else header
    header=re.sub(r'(<a href="/forums/"[^>]*)(>)',lambda m:m[1]+' aria-current="page"'+m[2] if 'aria-current' not in m[1] else m[0],header)
    def wrap(title,description,body,script=''):
        return f'''<!doctype html>
<html lang="en" class="forums-document"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#ffffff"><meta name="description" content="{escape(description)}"><title>{escape(title)} — TSP-01</title><link rel="stylesheet" href="/styles.css"><link rel="stylesheet" href="/forums/forums.css"><link rel="stylesheet" href="/forums/reader-theme.css"><link rel="canonical" href="https://tsp01.connextium.xyz{REPORT_ROUTE if script else '/forums/'}"></head>
<body class="forums-page token-report-theme"><a class="forum-skip" href="#forum-main">Skip to content</a>{header}{body}{footer}{script}</body></html>'''

    pdf_url=REPORT_ROUTE+'assets/'+PDF_NAME
    landing=f'''
<main id="forum-main" class="forum-layout forum-landing-layout">
  <aside class="forum-toc forum-hub-toc" aria-label="Forums contents"><div class="forum-toc-title">Contents</div><a href="#eu-reference" aria-current="location">EU Reference</a><a href="{REPORT_ROUTE}">Token framework</a></aside>
  <div class="forum-main-content">
    <header class="forum-heading"><div class="eyeb">Reference papers &amp; financial structures</div><h1 class="r-title">Forums</h1><p class="forum-lead">Research and reference papers on tokenised instruments, legal claims and financial architecture.</p></header>
    <section id="eu-reference" class="forum-category" aria-labelledby="eu-reference-title"><div class="forum-category-head"><h2 id="eu-reference-title">EU Reference</h2><span>European Union</span></div>
      <article class="forum-paper-card"><div class="forum-paper-label">Research report · Second edition</div><h3><a href="{REPORT_ROUTE}">Token purpose, rights,<br>movement and permissions</a></h3><p>An economic and legal framework for the purpose of a token, its holder’s enforceable rights, its movement and the permissions required at each stage.</p><div class="forum-paper-topics"><span>Economic purpose</span><span>Legal rights</span><span>Movement</span><span>Permissions</span></div><dl class="forum-paper-facts"><div><dt>Research cut-off</dt><dd>25 December 2026</dd></div><div><dt>Report</dt><dd>30 pages</dd></div><div><dt>Sources</dt><dd>50 primary references</dd></div><div><dt>Cases</dt><dd>EMT · debt · SPV · gold</dd></div></dl><div class="forum-actions"><a class="forum-button primary" href="{REPORT_ROUTE}">Read EU reference</a><a class="forum-button" href="{pdf_url}" download="{PDF_NAME}">Download PDF</a></div></article>
    </section>
  </div>
</main>'''
    (PUBLIC/'forums').mkdir(exist_ok=True)
    (PUBLIC/'forums/index.html').write_text(wrap('Forums','Reference papers on tokenised instruments, legal rights, movement and EU permissions.',landing))

    text=SOURCE.read_text();sources=json.loads(REFERENCES.read_text());toc=json.loads((CONTENT/'token-framework-toc.json').read_text())
    parts=text.split('<!-- PAGE -->')
    executive=parts[0].split('## Executive assessment',1)[1]
    sections=[{'id':'executive-assessment','title':'Executive assessment','page':1,'html':render_markdown(executive)}]
    for part in parts[1:]:
        title=re.search(r'^# (.+)$',part,re.M)[1]
        number=int(re.match(r'(\d+)\.',title)[1])
        content=re.sub(r'^\s*# [^\n]+\n','',part,count=1).replace('<!-- REFERENCES -->','')
        sections.append({'id':f'section-{number}','title':title,'page':toc[number][2],'html':render_markdown(content)})
    source_html='<p>Primary legal and institutional references. Legal provisions, supervisory guidance, institutional analysis and commercial disclosures have distinct status.</p><ol class="forum-sources">'
    for src in sources:
        source_html+=f'<li id="ref-{src["id"]}"><span class="forum-source-id">[{src["id"]}]</span><div><a href="{escape(src["url"],quote=True)}" target="_blank" rel="noopener noreferrer">{escape(src["title"])}</a><p>{escape(src["org"])}. {escape(src["locator"])}.</p><p class="forum-source-status">{escape(src["status"])}.</p></div></li>'
    source_html+='</ol>'
    sections.append({'id':'source-register','title':'Source register','page':27,'html':source_html})
    assert len(sections)==27
    assert all(len(s['html'])>250 for s in sections)
    short_titles={'executive-assessment':'Executive assessment','section-1':'1. Scope & regulatory clock','section-2':'2. Analytical framework','section-3':'3. Rights and claims','section-4':'4. Backing and performance','section-5':'5. Actors and obligations','section-6':'6. Custody and entitlement','section-7':'7. Transfer, payment, exchange','section-8':'8. Records and reserve movements','section-9':'9. EU instrument classification','section-10':'10. EMTs','section-11':'11. ARTs','section-12':'12. Securities, funds, deposits','section-13':'13. Service permissions','section-14':'14. Issuance and distribution','section-15':'15. Transfer and payment','section-16':'16. Exchange and settlement','section-17':'17. Redemption and maturity','section-18':'18. Operating duties','section-19':'19. EMT payment case','section-20':'20. Manufacturer debt case','section-21':'21. SPV debt case','section-22':'22. Gold ownership case','section-23':'23. Public examples','section-24':'24. Settlement evidence','section-25':'25. Conclusions','source-register':'Source register'}
    toc_links=''
    for section in sections:
        if section['id'] in ['executive-assessment','section-10','section-19','section-23']:
            group={'executive-assessment':'Framework and rights','section-10':'EU instruments and activities','section-19':'Practical cases','section-23':'Evidence and conclusions'}[section['id']]
            toc_links+=f'<div class="forum-toc-group">{group}</div>'
        toc_links+=f'<a href="#{section["id"]}" data-page="{section["page"]}" class="forum-toc-link"><span>{escape(short_titles[section["id"]])}</span><small>{section["page"]}</small></a>'
    reading=''.join(f'<section id="{s["id"]}" class="forum-section" data-pdf-page="{s["page"]}"><h2>{escape(s["title"])}</h2>{s["html"]}</section>' for s in sections)
    report=f'''
<main id="forum-main" class="forum-layout forum-report-layout" data-report-pdf="{pdf_url}">
  <aside class="forum-toc" aria-label="Report contents"><a class="forum-back" href="/forums/">Forums</a><div class="forum-toc-top"><div class="forum-toc-title">Contents</div><button class="forum-toc-toggle" type="button" aria-expanded="true" aria-controls="report-contents">Show contents</button></div><div class="forum-toc-links" id="report-contents" role="navigation" aria-label="Report sections">{toc_links}</div></aside>
  <div class="forum-main-content"><header class="forum-heading"><a class="forum-breadcrumb" href="/forums/#eu-reference">Forums / EU Reference</a><h1 class="r-title">Token purpose, rights,<br>movement and permissions</h1><p class="forum-lead">An economic and legal analysis of tokenised instruments within the European Union.</p><div class="forum-report-meta"><span>Second edition</span><span>Research cut-off: 25 December 2026</span><span>30 pages</span><span>50 primary references</span></div><div class="forum-toolbar"><div class="forum-view-switch" role="group" aria-label="Report view"><button type="button" data-view="reading" aria-pressed="true">Reading view</button><button type="button" data-view="pdf" aria-pressed="false">PDF view</button></div><a class="forum-button" href="{pdf_url}" download="{PDF_NAME}">Download PDF</a></div></header>
    <article class="forum-reading" id="reading-view" aria-label="EU reference report">{reading}</article>
    <section class="forum-pdf" id="pdf-view" aria-label="PDF report" hidden><p class="forum-pdf-help">Choose a section in Contents to open its PDF page. <a href="{pdf_url}" target="_blank" rel="noopener">Open PDF in a new tab</a></p><iframe title="Token purpose, rights, movement and permissions — PDF, second edition" data-src="{pdf_url}" loading="lazy"></iframe></section>
  </div>
</main>'''
    script='<script defer src="/forums/report-reader.js"></script>'
    (PUBLIC/'forums/eu-reference/token-framework/index.html').write_text(wrap('EU Reference — Token purpose, rights, movement and permissions','An EU instrument-and-activity framework covering token purpose, holder rights, custody, backing, lifecycle movements and regulatory permissions.',report,script))
    data={'category':'EU Reference','title':'Token purpose, rights, movement and permissions','edition':2,'researchCutoff':'2026-12-25','url':REPORT_ROUTE,'pdf':pdf_url,'pdfPages':30,'sourceCount':len(sources),'pdfSha256':hashlib.sha256((ASSETS/PDF_NAME).read_bytes()).hexdigest(),'contents':[{'id':s['id'],'title':s['title'],'page':s['page']} for s in sections]}
    (PUBLIC/'data/forums.json').write_text(json.dumps({'publications':[data]},indent=2))
    print(json.dumps({'landing':'/forums/','report':REPORT_ROUTE,'contents':len(sections),'sourceCount':len(sources),'pdfSha256':data['pdfSha256']}))

if __name__=='__main__':main()
