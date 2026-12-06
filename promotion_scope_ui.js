/* Requests only: preserve historic records and the separate command account process. */
function mdpdPromotionScope(){
 if(typeof S==='undefined'||!S?.user)return;
 const scope=S.promotion_scope;if(!scope)return;
 for(const b of document.querySelectorAll('[data-action="promotion"]')){if(!scope.can_request)b.hidden=true}
 for(const form of document.querySelectorAll('form[data-endpoint="promotion-create"]')){
  const proposed=form.querySelector('select[name="proposed"]');if(!proposed)continue;
  for(const option of [...proposed.options])if(option.value&&!scope.destinations.includes(option.value))option.remove();
  if(!form.querySelector('.promotion-scope-note')){
   const note=document.createElement('p');note.className='promotion-scope-note muted';note.textContent='Lieutenant+ only. Requests may be submitted for Probie, Officer and Senior Officer. Corporal and higher are outside this request process.';form.prepend(note);
  }
 }
}
if(typeof document!=='undefined'){
 const start=()=>{mdpdPromotionScope();new MutationObserver(mdpdPromotionScope).observe(document.body,{childList:true,subtree:true})};
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start,{once:true});else start();
}
