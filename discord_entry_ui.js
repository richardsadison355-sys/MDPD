/* Keep primary Discord entry and existing local-account sign-in. Hide obsolete access workflow and numeric access display. */
function mdpdEntryCleanup(root){
 if(!root||root.nodeType!==1)return;
 for(const b of root.querySelectorAll('button,a,[role="button"]')){
   const label=(b.textContent||'').trim();
   if(/^(?:request access|request portal access|request an account|access requests)$/i.test(label)||/^(?:public-request|request-access|access-request|public-access|public-access-request)$/.test(b.dataset.action||'')||b.dataset.id==='Access Requests')b.hidden=true;
 }
 for(const label of root.querySelectorAll('label')){
   if(!/^access level\b/i.test((label.textContent||'').trim()))continue;
   // Keep the actual control intact for legacy command account creation/editing,
   // but derive its value from selected rank, never an independent user choice.
   const field=label.querySelector('input[name="level"],select[name="level"]')||label.parentElement?.querySelector('input[name="level"],select[name="level"]');
   if(field){
     const f=field.closest('form'),rank=f?.querySelector('[name="rank"]');
     if(rank){const sync=()=>{const v=roleLevels[rank.value];if(v!==undefined)field.value=String(v)};sync();if(!rank.dataset.mdpdLevelSync){rank.dataset.mdpdLevelSync='yes';rank.addEventListener('change',sync)}}
     if(rank){const container=label.contains(field)?label:field.parentElement;if(container)container.hidden=true;}
   }else if(label.childElementCount===0)label.hidden=true;
 }
 const walker=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);
 let node;
 while((node=walker.nextNode())){
   if(node.parentElement?.closest('script,style,textarea,input,select,pre,.pre,[contenteditable="true"]'))continue;
   const old=node.nodeValue||'';
   const next=old.replace(/\s*[·|]\s*Access level\s*:\s*\d+\s*(?:\(assigned by command\))?/gi,'').replace(/\bAccess level\s*:\s*\d+\b/gi,'').replace(/\bAccess Level\s*\d+\b/gi,'');
   if(next!==old)node.nodeValue=next;
 }
 // Move the existing Discord login block ahead of the local sign-in form.
 for(const discord of root.querySelectorAll('.discord-login')){
   const p=discord.parentElement,local=Array.from(p?.children||[]).find(x=>x.tagName==='FORM'&&x.querySelector('input[type=password]'));
   if(!local)continue;
   if(discord.nextElementSibling!==local)p.insertBefore(discord,local);
   if(!local.querySelector('.mdpd-main-login-label')){const label=document.createElement('h3');label.className='mdpd-main-login-label';label.textContent='Existing account sign-in';local.prepend(label);}
 }
}
if(typeof document!=='undefined'){
 const start=()=>{const root=document.querySelector('#app')||document.body;if(!root)return;mdpdEntryCleanup(root);if(typeof MutationObserver!=='undefined')new MutationObserver(()=>mdpdEntryCleanup(root)).observe(root,{childList:true,subtree:true,characterData:true});};
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start,{once:true});else start();
}
