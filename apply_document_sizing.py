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
.sop-pages figcaption{padding:10px 4px;color:#111}
.mdpd-document-tools{display:flex;align-items:center;flex-wrap:wrap;gap:8px;margin:14px 0;padding:12px;border:1px solid #294b72;border-radius:10px;background:#102b4d;color:#fff}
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
p=Path('static/index.html');s=p.read_text();s=re.sub(r'/app\.js\?v=[^"\x27 ]+','/app.js?v=ride-wizard-57',s);s=re.sub(r'/style\.css\?v=[^"\x27 ]+','/style.css?v=ride-wizard-57',s);p.write_text(s)
print('Responsive document sizing applied.')

p=Path('static/style.css')
p.write_text(p.read_text()+'''
.ride-wizard-modal{width:min(960px,calc(100% - 24px));max-width:960px;max-height:92dvh;border:1px solid #77905e;border-radius:16px}
.ride-wizard-modal .ride-wizard{padding:0!important;margin:0;border:0;overflow:hidden}
.ride-wizard-header,.ride-dashboard-head{display:flex;align-items:center;gap:16px;flex-wrap:wrap}
.ride-wizard-header{padding:22px;background:#103b2b;border-bottom:4px solid #d4af52}
.ride-wizard-header img,.ride-dashboard-head img{width:76px;height:76px;object-fit:contain;border-radius:8px;flex:none}
.ride-wizard-header div,.ride-dashboard-head div{flex:1;min-width:170px}
.ride-wizard-header h2,.ride-dashboard-head h3{margin:6px 0}
.ride-wizard-header p,.ride-dashboard-head p{margin:4px 0;color:#c8d5b2}
.ride-wizard-header small{font-size:11px;color:#d4af52!important;letter-spacing:.07em;font-weight:700}
.ride-wizard-form{display:block;padding:24px}
.ride-progress{border-bottom:1px solid #56764e;padding-bottom:18px;margin-bottom:20px}
.ride-progress-label{display:flex;justify-content:space-between;align-items:center;color:#e6c66d}
.ride-progress progress{width:100%;height:12px;margin:10px 0;accent-color:#d4af52}
.ride-step-list{list-style:none;display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:8px;padding:0;margin:8px 0 0}
.ride-step-list li{font-size:12px;color:#c8d5b2;border:1px solid #56764e;padding:8px;border-radius:8px;overflow-wrap:anywhere}
.ride-step-list li span{display:block;font-weight:750;color:#e6c66d}
.ride-step-list li[aria-current=step]{background:#d4af52;color:#103b2b;border-color:#d4af52;font-weight:750}
.ride-step-list li[aria-current=step] span{color:#103b2b}
.ride-step-list li.complete{background:#245039;border-color:#b9953e}
.ride-stage[hidden],.ride-wizard [hidden]{display:none!important}
.ride-stage-title{margin-bottom:20px}
.ride-stage-title h3{font-size:24px;margin:5px 0!important}
.ride-stage-title p{color:#c8d5b2;margin:6px 0}
.ride-stage-title small{font-weight:750;letter-spacing:.08em}
.ride-field{display:flex;flex-direction:column;gap:6px;margin-bottom:18px;min-width:0}
.ride-field label{font-weight:700;margin:0}
.ride-field label span{color:#d4af52}
.ride-field small{line-height:1.5}
.ride-field textarea{min-height:130px;resize:vertical}
.ride-field-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px 16px}
.ride-field-grid .ride-field{margin-bottom:8px}
.ride-instructor{display:flex;flex-direction:column;gap:6px;background:#204c36;border:1px solid #77905e;border-left:4px solid #d4af52;border-radius:8px;padding:14px;margin:12px 0 20px}
.ride-instructor strong{color:#e6c66d}.ride-instructor span{font-size:13px;color:#c8d5b2}
.ride-review dl{margin:0 0 18px}.ride-review dt{font-weight:700;color:#e6c66d;border-top:1px solid #56764e;padding:10px 0 4px}.ride-review dd{margin:0 0 12px;white-space:pre-wrap;overflow-wrap:anywhere}
.ride-wizard-actions{display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap;border-top:1px solid #56764e;padding-top:16px;margin-top:18px}
.ride-wizard .division-certify{align-items:flex-start}.ride-wizard .division-certify input{width:auto!important;flex:none}
.ride-metrics{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin-top:18px}
.ride-metrics div{background:#204c36;border:1px solid #56764e;border-radius:8px;padding:12px;display:flex;flex-direction:column;gap:6px}.ride-metrics strong{font-size:26px;color:#e6c66d}
.ride-protocol ol{padding-left:24px}.ride-protocol li{padding:10px 0;border-bottom:1px solid #56764e}.ride-protocol li:last-child{border:0}.ride-protocol li p{margin:5px 0;color:#c8d5b2}
@media(max-width:650px){.ride-wizard-modal{width:100%;max-width:100%;max-height:95dvh;margin:auto 0 0;border-radius:16px 16px 0 0}.ride-wizard-header,.ride-wizard-form{padding:16px}.ride-wizard-header img,.ride-dashboard-head img{width:54px;height:54px}.ride-field-grid{grid-template-columns:1fr}.ride-step-list{gap:3px}.ride-step-list li{padding:5px;font-size:10px}.ride-metrics{gap:6px}.ride-metrics div{padding:8px}.ride-wizard-actions button{flex:1}}
''')

p=Path('static/style.css');p.write_text(p.read_text()+'''
.loa-wizard-modal:not([open]){display:none!important}.loa-wizard-modal[open]{overflow:auto}.loa-wizard-modal .loa-step-list{grid-template-columns:repeat(4,minmax(0,1fr))}.loa-wizard-modal .ride-field input{min-height:48px;width:100%;box-sizing:border-box}.loa-wizard-modal .ride-field textarea{min-height:170px;width:100%;box-sizing:border-box}.loa-wizard-modal .ride-wizard-header h2{color:#f4e5b6!important}.loa-wizard-modal .ride-wizard-form>.mdpd-form-masthead{display:none!important}
''')


# Roster-specific masthead, retaining existing download, upload and viewing controls.
p=Path('static/app.js')
p.write_text(p.read_text()+r"""
function dpdRosterMasthead(){
 for(const reader of document.querySelectorAll('.roster-reader')){
  if(reader.querySelector('.dpd-roster-masthead'))continue;
  const section=document.createElement('header');section.className='dpd-roster-masthead';
  section.innerHTML='<img src="/dpd-badge-approved.png?v=20261210-2" alt="Dallas Police Department badge"><div><small>HEART OF TEXAS ROLEPLAY · OFFICE OF COMMAND STAFF</small><h2>Dallas Police Department</h2><p>Personnel Roster</p></div>';
  reader.prepend(section);
 }
}
if(typeof document!=='undefined'){
 const start=()=>{dpdRosterMasthead();new MutationObserver(dpdRosterMasthead).observe(document.body,{childList:true,subtree:true});};
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start,{once:true});else start();
}
""")
p=Path('static/style.css')
p.write_text(p.read_text()+"""
.dpd-roster-masthead{display:flex;gap:20px;align-items:center;box-sizing:border-box;background:linear-gradient(115deg,#07152c,#163963)!important;color:white!important;padding:22px 24px;border-radius:10px;border-bottom:4px solid #b8c8dd;margin-bottom:18px}
.dpd-roster-masthead img{width:84px;height:96px;object-fit:contain;flex:none}
.dpd-roster-masthead h2{font-size:clamp(19px,3vw,30px);margin:7px 0!important;color:#fff!important}
.dpd-roster-masthead small{color:#c9d9ec!important;font-size:11px;letter-spacing:.07em}
.dpd-roster-masthead p{color:#e0e8f4!important;margin:0;font-weight:650}
@media(max-width:550px){.dpd-roster-masthead{padding:14px;gap:12px}.dpd-roster-masthead img{width:56px;height:70px}.dpd-roster-masthead small{font-size:9px}}
""")
