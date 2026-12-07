
/* Apply the same official logo to native and dynamically inserted operational forms. */
function mdpdBrandForms(){
 const scope=document.querySelector('#app')||document.body;
 if(!scope)return;
 for(const f of scope.querySelectorAll('form')){
   if(f.matches('[role="search"],.landing-site-search')||f.closest('[role="search"],.landing-search-control')||f.classList.contains('fto-wizard-form')||f.classList.contains('ride-wizard-form')||f.classList.contains('nav-search')||f.closest('.nav-search')||f.querySelector(':scope > .mdpd-form-masthead'))continue;
   if(f.closest('.recruitment-form,.manual-loa-modal')&&f.closest('.card')?.querySelector('.recruitment-banner .brand'))continue;
   if(!f.querySelector('input:not([type=hidden]),textarea,select'))continue;
   const endpoint=(f.dataset.endpoint||'').replace(/[-_]/g,' ').trim();
   const header=document.createElement('div');header.className='mdpd-form-masthead';
   const img=document.createElement('img');img.src='/mdpd-official-logo.png';img.alt='MDPD official logo';
   const text=document.createElement('div'),small=document.createElement('small'),strong=document.createElement('strong'),label=document.createElement('span');
   small.textContent='ATLANTIC COAST ROLEPLAY · OFFICE OF COMMAND STAFF';
   strong.textContent='Miami-Dade Police Department';
   label.className='mdpd-form-label';label.textContent=endpoint?endpoint.replace(/\b\w/g,c=>c.toUpperCase()):'Official personnel portal form';
   text.append(small,strong,label);header.append(img,text);f.prepend(header);
 }
}
if(typeof document!=='undefined'){
 const start=()=>{mdpdBrandForms();const root=document.querySelector('#app')||document.body;if(root&&typeof MutationObserver!=='undefined')new MutationObserver(()=>mdpdBrandForms()).observe(root,{childList:true,subtree:true});};
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start,{once:true});else start();
}

/* Hide hosting-provider addresses in visible chrome, never modify actual links or user-entered records. */
function mdpdHideHostingLabels(root){
 if(!root)return;
 const pattern=/(?:https?:\/\/)?(?:[a-z0-9-]+-)?production\.up\.railway\.app(?:\/)?/gi;
 const scope=root.nodeType===3?root.parentElement:root;
 if(!scope||scope.closest?.('script,style,textarea,input,select,pre,.pre,[contenteditable="true"]'))return;
 const clean=node=>{
   if(node.parentElement?.closest('script,style,textarea,input,select,pre,.pre,[contenteditable="true"]'))return;
   const old=node.nodeValue;if(!old||!old.toLowerCase().includes('production.up.railway.app'))return;
   const updated=old.replace(pattern,'MDPD Personnel Portal');
   if(updated!==old)node.nodeValue=updated;
 };
 if(root.nodeType===3){clean(root);return;}
 const walker=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);
 let node;while((node=walker.nextNode()))clean(node);
}
if(typeof document!=='undefined'){
 const hideStart=()=>{
   document.title=document.title.replace(/(?:https?:\/\/)?(?:[a-z0-9-]+-)?production\.up\.railway\.app(?:\/)?/gi,'MDPD Personnel Portal');
   mdpdHideHostingLabels(document.body);
   if(typeof MutationObserver!=='undefined')new MutationObserver(records=>{for(const r of records){if(r.type==='characterData')mdpdHideHostingLabels(r.target);else for(const node of r.addedNodes)mdpdHideHostingLabels(node)}}).observe(document.body,{childList:true,subtree:true,characterData:true});
 };
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',hideStart,{once:true});else hideStart();
}
