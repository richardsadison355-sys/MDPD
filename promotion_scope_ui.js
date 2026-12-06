/* Requests only: preserve historic records and the separate command account process. */
function mdpdPromotionScope(){
 if(typeof S==='undefined'||!S?.user)return;
 const scope=S.promotion_scope;if(!scope)return;
 for(const b of document.querySelectorAll('[data-action="promotion"]')){if(!scope.can_request)b.hidden=true}
 for(const form of document.querySelectorAll('form[data-endpoint="promotion-create"]')){
  const proposed=form.querySelector('select[name="proposed"]');if(!proposed)continue;
  if(!proposed.dataset.juniorScope){proposed.dataset.juniorScope='yes';const target=form.querySelector('select[name="target_id"]');const order=['Cadet','Probie','Officer','Senior Police Officer'];const populate=()=>{const person=(S.roster||[]).find(x=>String(x.id)===String(target?.value));const current=person?order.indexOf(person.rank):-1;const selected=proposed.value;proposed.replaceChildren();const empty=document.createElement('option');empty.value='';empty.textContent='Select requested rank';proposed.append(empty);for(const rank of order.slice(1)){if(!scope.destinations.includes(rank)||(person&&(current<0||order.indexOf(rank)<=current)))continue;const option=document.createElement('option');option.value=rank;option.textContent=typeof mdpdRankLabel==='function'?mdpdRankLabel(rank):rank;proposed.append(option)}if([...proposed.options].some(x=>x.value===selected))proposed.value=selected;};populate();if(target)target.addEventListener('change',populate);}
  if(!form.querySelector('.promotion-scope-note')){
   const note=document.createElement('p');note.className='promotion-scope-note muted';note.textContent='Lieutenant+ only. Requests may be submitted for Probie, Officer and Senior Officer. Corporal and higher are outside this request process.';form.prepend(note);
  }
 }
}
if(typeof document!=='undefined'){
 const start=()=>{mdpdPromotionScope();new MutationObserver(mdpdPromotionScope).observe(document.body,{childList:true,subtree:true})};
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start,{once:true});else start();
}
