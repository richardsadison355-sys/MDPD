
/* Apply the same official logo to native and dynamically inserted operational forms. */
function mdpdBrandForms(){
 const scope=document.querySelector('#app')||document.body;
 if(!scope)return;
 for(const f of scope.querySelectorAll('form')){
   if(f.classList.contains('nav-search')||f.closest('.nav-search')||f.querySelector(':scope > .mdpd-form-masthead'))continue;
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
