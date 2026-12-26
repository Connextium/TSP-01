import fs from 'node:fs';
import path from 'node:path';
import {createHash} from 'node:crypto';
const pub=path.resolve('public');
const errors=[];
const ok=(yes,message)=>{if(!yes)errors.push(message)};
const has=(p)=>fs.existsSync(path.join(pub,p));
const read=(p)=>fs.readFileSync(path.join(pub,p),'utf8');
const chapters=['tokenization','rwa','money','capital','liquidity','settlement','dlt','controls','governance'];
const catalog=JSON.parse(read('data/catalog.json'));
ok(catalog.reports.length===24,'Expected 24 reports and references');
for(const name of ['index.html','styles.css','hero.js','report-filter.js','research/index.html','reports/index.html','methodology/index.html','evidence/index.html'])ok(has(name),'Missing '+name);
const pages=[];
function walk(dir){for(const name of fs.readdirSync(dir)){const full=path.join(dir,name);if(fs.statSync(full).isDirectory())walk(full);else if(name==='index.html')pages.push(full)}}
walk(pub);
for(const p of pages){
 const text=fs.readFileSync(p,'utf8');
 if(text.includes('class="site-header"')){
  const forums=text.indexOf('href="/forums/"');
  const research=text.indexOf('<summary>Research');
  ok(forums>=0&&forums<research,'Forums must precede Research in '+p);
 }
 for(const [,href] of text.matchAll(/href="([^"]+)"/g)){
  ok(!href.includes('{')&&!href.includes('}'),'Template link in '+p+': '+href);
  if(href.startsWith('/')){
   const trimmed=href.split(/[?#]/)[0].replace(/^\/+/, '');
   ok(has(trimmed)||has(path.posix.join(trimmed,'index.html')),'Missing internal link '+href+' in '+p);
  }
 }
}
for(const chapter of chapters)ok(has('research/'+chapter+'/index.html'),'Missing chapter '+chapter);
for(const report of catalog.reports){
 const reportHtml=report.url.replace(/^\/+/, '')+'index.html';
 ok(has(reportHtml),'Missing report '+report.url);
 if(!has(reportHtml))continue;
 const html=read(reportHtml);
 if(['visual-reference','brief'].includes(report.format)){
  const expectedPages=report.format==='brief'?9:15;
  ok(report.pdfPages===expectedPages&&report.contents.length===expectedPages,'Incorrect PDF publication page count');
  ok(html.includes('data-initial-view="reading"'),'Reports must open in HTML reading view');
  ok(html.includes('href="'+report.euReferenceUrl+'"'),'Missing Forums EU Reference link');
  const pdfPath=report.pdf.replace(/^\/+/, '');
  ok(has(pdfPath),'Missing combined reference PDF');
  if(has(pdfPath))ok(createHash('sha256').update(fs.readFileSync(path.join(pub,pdfPath))).digest('hex')===report.pdfSha256,'Combined PDF differs from the saved second edition');
  const ids=[...html.matchAll(/\bid="([^"]+)"/g)].map(m=>m[1]);
  ok(ids.length===new Set(ids).size,'Duplicate combined reference IDs');
  for(const [index,sheet] of report.contents.entries()){
   ok(sheet.page===index+1,'Incorrect combined PDF sheet order');
   ok(ids.includes(sheet.id),'Missing combined reference sheet '+sheet.id);
   ok(html.includes('href="#'+sheet.id+'" data-page="'+sheet.page+'"'),'Missing combined Contents mapping '+sheet.id);
   if(report.format==='visual-reference')ok(html.includes('data-open-pdf="'+sheet.page+'"'),'Missing PDF sheet link '+sheet.id);
  }
  const chapter=read('research/'+report.chapter+'/index.html');
  const extension=chapter.slice(chapter.indexOf('id="extensible-research-structure"'));
  ok(extension.includes('href="'+report.url+'"'),'Combined reference must be appended within Extensible Research Structure');
  ok(read('reports/index.html').includes('href="'+report.url+'"'),'Missing combined reference in Reports library');
  if(report.format==='brief'){
   for(const marker of ['Token Framework','EUR265,000','EUR10,600','EUR2,100','EMT','source-register'])ok(html.includes(marker),'Missing brief content '+marker);
   ok(chapter.includes('token-framework-featured'),'The Token Framework brief must be highlighted');
  }
 }else{
  for(const section of ['id="literature"','id="architecture"','id="worked-case"','id="failure"','id="references"'])ok(html.includes(section),'Missing '+section+' in '+report.url);
 }
 ok(read('research/'+report.chapter+'/index.html').includes('href="'+report.url+'"'),'Missing chapter report link '+report.url);
}
for(const alias of ['rwa/index.html','reports/rwa/index.html'])ok(has(alias),'Missing shorthand route '+alias);
ok(read('index.html').includes('Beyond Tokens.'),'Missing original hero');
ok(read('index.html').includes('Programme-%1'),'Incorrect header');
const forumCatalog=JSON.parse(read('data/forums.json'));
for(const publication of forumCatalog.publications){
 const route=publication.url.replace(/^\/+/, '')+'index.html';
 const html=read(route);
 ok(read('forums/index.html').includes('href="'+publication.url+'"'),'Missing Forums publication link');
 ok(has(publication.pdf.replace(/^\/+/,'')),'Missing Forums PDF');
 ok(publication.contents.length===27,'EU reference must include all 27 contents entries');
 for(const section of publication.contents){
  ok(html.includes('id="'+section.id+'"'),'Missing forum section '+section.id);
  ok(html.includes('href="#'+section.id+'"'),'Missing Contents link '+section.id);
  const block=html.match(new RegExp('<section id="'+section.id+'"[\\s\\S]*?</section>'))?.[0]||'';
  ok(block.length>250,'Empty forum section '+section.id);
 }
 for(const marker of ['EUR265,000','OperatingCo','MiCA','id="reading-view"','id="pdf-view"'])ok(html.includes(marker),'Missing EU reference content '+marker);
 ok(!html.includes('{{')&&!html.includes('<!-- PAGE -->'),'Unrendered forum source markup');
 const ids=[...html.matchAll(/\bid="([^"]+)"/g)].map(m=>m[1]);
 ok(ids.length===new Set(ids).size,'Duplicate IDs in EU reference');
 for(const [,href] of html.matchAll(/href="#([^"]+)"/g))ok(ids.includes(href),'Broken reference anchor '+href);
}
if(errors.length){console.error('Validation issues: '+errors.length);errors.forEach(x=>console.error(' - '+x));process.exit(1)}
console.log('TSP-01 validated: '+chapters.length+' chapters; '+catalog.reports.length+' reports and references; '+pages.length+' HTML pages.');
