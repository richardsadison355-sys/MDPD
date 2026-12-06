from pathlib import Path
import re
p=Path('static/style.css')
p.write_text(p.read_text()+'''
/* Document previews preserve original proportions, with independent horizontal scrolling. */
.main,.content,.card{min-width:0}
.sop-reader,.roster-reader{width:100%;max-width:none!important;min-width:0;box-sizing:border-box}
.sop-pages{display:block!important;width:100%;max-width:none!important;overflow-x:auto!important;overscroll-behavior-inline:contain;padding:8px 0 20px;box-sizing:border-box}
.sop-pages figure{display:block!important;width:var(--document-width,100%)!important;max-width:none!important;margin:0 auto 28px!important;padding:0!important;box-sizing:border-box}
.sop-pages figure img{display:block!important;width:100%!important;height:auto!important;max-width:none!important;max-height:none!important;object-fit:contain!important;aspect-ratio:auto!important}
.sop-pages figcaption{padding:10px 4px;color:#e6c66d}
.mdpd-document-tools{display:flex;align-items:center;flex-wrap:wrap;gap:8px;margin:14px 0;padding:12px;border:1px solid #77905e;border-radius:10px;background:#103b2b;color:#e6c66d}
.mdpd-document-tools button{min-height:40px}
iframe[src*=".pdf"],object[data*=".pdf"],embed[src*=".pdf"]{display:block;width:100%!important;max-width:none!important;height:85vh!important;min-height:480px;border:0}
@media(max-width:850px){.sop-pages{--document-width:800px}.roster-reader .sop-pages{--document-width:1100px}.sop-pages figure{margin-left:0!important}.mdpd-document-tools{position:sticky;top:65px;z-index:2}iframe[src*=".pdf"],object[data*=".pdf"],embed[src*=".pdf"]{height:80dvh!important;min-height:360px}}
''')
p=Path('static/app.js')
p.write_text(p.read_text()+'''
function mdpdDocumentSizing(){
 for(const pages of document.querySelectorAll('.sop-pages')){
  if(pages.dataset.documentSizing)continue;
  pages.dataset.documentSizing='yes';
  const tools=document.createElement('div');tools.className='mdpd-document-tools';
  const label=document.createElement('span');label.textContent='Document size';tools.append(label);
  const set=(v)=>{pages.style.setProperty('--document-width',v);pages.scrollLeft=0;};
  for(const [name,value] of [['Fit width','100%'],['Readable size',pages.closest('.roster-reader')?'1100px':'800px'],['Large print',pages.closest('.roster-reader')?'1600px':'1200px']]){
   const b=document.createElement('button');b.type='button';b.textContent=name;b.onclick=()=>set(value);tools.append(b);
  }
  const hint=document.createElement('small');hint.textContent='Scroll sideways when enlarged. Original page proportions are preserved.';tools.append(hint);pages.before(tools);
 }
 for(const frame of document.querySelectorAll('iframe[src*=".pdf"],object[data*=".pdf"],embed[src*=".pdf"]')){
  if(frame.dataset.documentSizing)continue;frame.dataset.documentSizing='yes';
  const url=frame.getAttribute('src')||frame.getAttribute('data');if(!url)continue;
  const tools=document.createElement('div');tools.className='mdpd-document-tools';
  const a=document.createElement('a');a.href=url;a.target='_blank';a.rel='noopener';a.textContent='Open full-size PDF';tools.append(a);frame.before(tools);
 }
}
if(typeof document!=='undefined'){
 const start=()=>{mdpdDocumentSizing();new MutationObserver(mdpdDocumentSizing).observe(document.body,{childList:true,subtree:true});};
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start,{once:true});else start();
}
''')
p=Path('static/index.html');s=p.read_text();s=re.sub(r'/app\.js\?v=[^"\x27 ]+','/app.js?v=document-sizing-56',s);s=re.sub(r'/style\.css\?v=[^"\x27 ]+','/style.css?v=document-sizing-56',s);p.write_text(s)
print('Responsive document sizing applied.')
