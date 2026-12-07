/* Website-only help desk. All access and mutations are checked by the server. */
let mdpdSupportSelected=null,mdpdSupportFilter='all',mdpdSupportSearch='',mdpdSupportCleanup=new Set(),mdpdSupportAccount=null;
function mdpdSupportTime(epoch){return new Date(Number(epoch)*1000).toLocaleString();}
function mdpdSupportForm(action,id,label,extra='',cls='primary'){
 return '<form data-endpoint="'+action+'" data-id="'+esc(id)+'" class="support-inline"><input type="hidden" name="id" value="'+esc(id)+'">'+extra+'<div class="formerror"></div><button class="'+cls+'" type="submit">'+esc(label)+'</button></form>';
}
function mdpdSupportView(){
 const d=S?.support_desk;if(!d?.allowed)return heading('Help Needed','Restricted workspace')+'<section class="card"><p>Your account does not have the Support tag.</p></section>';
 const all=d.tickets||[],mine=t=>Number(t.staff_account)===Number(S.user.id),pending=all.filter(t=>!t.staff_account).length,open=all.length-pending;
 const valid=new Set(all.map(t=>String(t.id)));mdpdSupportCleanup=new Set([...mdpdSupportCleanup].filter(id=>valid.has(id)));
 const records=all.filter(t=>(mdpdSupportFilter==='all'||(mdpdSupportFilter==='pending'&&!t.staff_account)||(mdpdSupportFilter==='open'&&!!t.staff_account)||(mdpdSupportFilter==='mine'&&mine(t))||(mdpdSupportFilter==='claimed'&&t.staff_account))&&[t.id,t.name,t.subject,t.category].join(' ').toLowerCase().includes(mdpdSupportSearch.toLowerCase()));
 const t=records.find(t=>String(t.id)===String(mdpdSupportSelected))||records[0];mdpdSupportSelected=t?.id??null;
 const cards=records.map(r=>'<div class="support-row-wrap">'+(d.manage?'<label class="support-select-clean"><input type="checkbox" data-support-clean-id="'+esc(r.id)+'" aria-label="Select MDPD-TKT-'+esc(r.id)+' for cleanup" '+(mdpdSupportCleanup.has(String(r.id))?'checked':'')+'></label>':'')+'<button type="button" class="support-ticket-row '+(r.id===t?.id?'selected':'')+'" data-support-select="'+esc(r.id)+'"><small>MDPD-TKT-'+esc(r.id)+' · '+esc(r.category)+'</small><strong>'+esc(r.subject)+'</strong><span>'+esc(r.name)+' · '+esc(r.staff_account?(mine(r)?'Open · Assigned to you':'Open · Claimed'):'Pending · Unclaimed')+'</span></button></div>').join('');
 let detail='<p class="muted">No tickets match your filters.</p>';
 if(t){
 const bubble=(who,body,time,staff)=>'<article class="support-bubble '+(staff?'staff':'visitor')+'"><header><strong>'+esc(who)+'</strong><small>'+esc(mdpdSupportTime(time))+'</small></header><p>'+esc(body)+'</p></article>';
 const chat=bubble(t.name,t.message,t.created,false)+(t.replies||[]).map(m=>bubble(m.author,m.message,m.created,m.origin==='staff')).join('');
 detail='<div class="support-detail-head"><div><small>MDPD-TKT-'+esc(t.id)+' · '+esc(t.category)+'</small><h3>'+esc(t.subject)+'</h3><p>'+esc(t.name)+' · '+esc(t.staff_account?'Assigned to '+(t.staff_name||'Support Staff'):'Awaiting claim')+'</p></div><div>'+(!t.staff_account?mdpdSupportForm('support-claim',t.id,'Claim ticket'):mine(t)?mdpdSupportForm('support-close',t.id,'Close & delete','<input type="hidden" name="confirm" value="yes">','danger'):'<span class="tag">Claimed</span>')+(d.manage&&!mine(t)?mdpdSupportForm('support-delete',t.id,'Delete ticket','<input type="hidden" name="confirm" value="yes">','danger'):'')+'</div></div><div class="support-conversation">'+chat+'</div>'+
 (mine(t)?'<form class="support-compose" data-endpoint="support-reply" data-id="'+esc(t.id)+'"><input type="hidden" name="id" value="'+esc(t.id)+'"><label>Reply to visitor<textarea name="message" required maxlength="3000" rows="4" placeholder="Write your reply…"></textarea></label><div class="formerror"></div><button class="primary" type="submit">Send reply</button></form>':'<p class="muted">Claim the ticket before responding. Only the assigned support staff member may reply or close.</p>');
 }
 return heading('Help Needed','Website support desk · Private customer conversations','<button type="button" data-support-refresh>Refresh tickets</button>')+'<section class="card support-hero"><div><small>MDPD · SUPPORT SERVICES</small><h2>Help Needed</h2><p>All open Contact Us requests are delivered here. Claim a ticket to respond.</p></div><span class="website-support-tag">SUPPORT</span></section><section class="support-metrics">'+[['all','All tickets',all.length],['pending','Pending tickets',pending],['open','Open tickets',open],['mine','My tickets',all.filter(mine).length]].map(([value,label,count])=>'<button type="button" class="card support-metric '+(value===mdpdSupportFilter?'selected':'')+'" data-support-view="'+value+'" aria-pressed="'+(value===mdpdSupportFilter)+'"><small>'+label+'</small><strong>'+count+'</strong></button>').join('')+'</section><section class="support-workspace"><aside class="card support-list"><h3>Ticket queue</h3><label>Search tickets<input type="search" data-support-search value="'+esc(mdpdSupportSearch)+'" placeholder="Name, subject, ticket ID"></label><label>Status<select data-support-filter>'+[['all','All tickets'],['pending','Pending · unclaimed'],['open','Open · claimed'],['mine','My tickets']].map(([v,l])=>'<option value="'+v+'" '+(v===mdpdSupportFilter?'selected':'')+'>'+l+'</option>').join('')+'</select></label>'+(d.manage?'<div class="support-clean-tools"><button type="button" data-support-select-visible>Select visible (up to 100)</button><button type="button" data-support-clear-selection>Clear selection</button><button type="button" class="danger" data-support-clean '+(!mdpdSupportCleanup.size?'disabled':'')+'>Clean selected ('+mdpdSupportCleanup.size+')</button><p class="muted">Commander+ only. Selected tickets are permanently deleted after confirmation.</p></div>':'')+'<div class="support-rows">'+(cards||'<p class="muted">No tickets found.</p>')+'</div></aside><section class="card support-detail">'+detail+'</section></section>';
}
function mdpdSupportAccessPanel(){
 const d=S?.support_desk;if(!d?.manage)return '';
 const accounts=d.accounts||[];
 return '<section class="card support-access"><h3>Support access management</h3><p>Police Commander+ only. Turn on the Support tag to authorize website ticket access. Turning it off immediately revokes access and releases assigned tickets. Command rank alone does not grant support access.</p><label>Find an account<input type="search" data-support-account-search placeholder="Search personnel"></label><div class="support-account-list">'+accounts.map(p=>'<div class="support-account" data-support-account="'+esc((p.username+' '+(p.display_name||'')+' '+p.rank).toLowerCase())+'"><div><strong>'+esc(p.display_name||p.username)+'</strong> <small>'+esc(p.username)+' · '+esc(p.rank)+'</small>'+(p.support?' <span class="website-support-tag">SUPPORT</span>':'')+'</div><form data-endpoint="support-access" data-id="'+esc(p.id)+'" class="support-inline"><input type="hidden" name="id" value="'+esc(p.id)+'"><input type="hidden" name="enabled" value="'+(p.support?'no':'yes')+'"><div class="formerror"></div><button type="submit" role="switch" aria-label="Support access for '+esc(p.username)+'" aria-checked="'+!!p.support+'" class="support-switch '+(p.support?'on':'')+'" '+(!p.active&&!p.support?'disabled':'')+'><span></span>'+ (p.support?'On':'Off')+'</button></form></div>').join('')+'</div></section>';
}
let mdpdSupportLoadSequence=0,mdpdSupportBusy=false;
function mdpdSupportResult(result){
 const candidates=[result,result?.result,result?.data,result?.result?.data];
 return candidates.find(x=>typeof x?.deleted_count==='number')||result;
}
function mdpdSupportState(result){
 const candidates=[result,result?.support_desk,result?.state?.support_desk,result?.result?.support_desk,result?.result,result?.data?.support_desk,result?.data,result?.result?.data?.support_desk];
 return candidates.find(x=>typeof x?.allowed==='boolean');
}
function mdpdSupportAccept(result,account){
 if(!S?.user||String(S.user.id)!==String(account))return false;
 const next=mdpdSupportState(result);
 if(!next)return false;
 ++mdpdSupportLoadSequence;
 S.support_desk=next;render();return true;
}
async function mdpdSupportDelete(endpoint,data,account,ids){
 const response=await api(endpoint,data);
 if(!S?.user||String(S.user.id)!==String(account))return;
 const receipt=mdpdSupportResult(response);
 for(const id of ids)mdpdSupportCleanup.delete(String(id));
 mdpdSupportSelected=null;
 if(!mdpdSupportAccept(response,account)){
   const removed=new Set(ids.map(String));
   if(S.support_desk?.tickets)S.support_desk.tickets=S.support_desk.tickets.filter(t=>!removed.has(String(t.id)));
   render();await mdpdReloadSupport(account);
 }
 const count=receipt?.deleted_count;
 const skipped=receipt?.already_removed||0;
 toast(typeof count==='number'?(count+' ticket'+(count===1?'':'s')+' deleted.'+(skipped?' '+skipped+' already removed.':'')):'Ticket list updated.');
}
async function mdpdReloadSupport(account){
 const seq=++mdpdSupportLoadSequence;
 try{
   const result=await api('support-read',{});
   if(seq!==mdpdSupportLoadSequence||!S?.user||String(S.user.id)!==String(account)||!['Help Needed','Support'].includes(page))return;
   const next=mdpdSupportState(result);
   if(typeof next?.allowed!=='boolean')throw new Error('Could not refresh support tickets.');
   S.support_desk=next;render();
 }catch(err){if(seq===mdpdSupportLoadSequence&&S?.user&&String(S.user.id)===String(account)&&['Help Needed','Support'].includes(page))toast(err.message,true);}
}
async function mdpdOpenHelp(){
 if(!S?.user||!S.support_desk?.allowed)return;
 const account=String(S.user.id);
 if(mdpdSupportAccount!==account){mdpdSupportAccount=account;mdpdSupportCleanup.clear();mdpdSupportSelected=null;}
 mdpdSupportFilter='all';mdpdSupportSearch='';page='Help Needed';render();
 await mdpdReloadSupport(account);
}
if(typeof document!=='undefined'){
 document.addEventListener('click',async e=>{
  const nav=e.target.closest?.('.navbtn[data-id="Help Needed"],.navbtn[data-id="Support"]');
  if(!nav)return;e.preventDefault();e.stopImmediatePropagation();await mdpdOpenHelp();
 },true);
 document.addEventListener('click',async e=>{
  const view=e.target.closest?.('[data-support-view]');if(view){mdpdSupportFilter=view.dataset.supportView;mdpdSupportSelected=null;render();return;}
  if(e.target.closest?.('[data-support-select-visible]')){for(const el of document.querySelectorAll('[data-support-clean-id]')){if(mdpdSupportCleanup.size>=100)break;mdpdSupportCleanup.add(el.dataset.supportCleanId);}render();return;}
  if(e.target.closest?.('[data-support-clear-selection]')){mdpdSupportCleanup.clear();render();return;}
  const clean=e.target.closest?.('[data-support-clean]');if(clean){
   if(mdpdSupportBusy||!S.support_desk?.allowed||!S.support_desk?.manage||!mdpdSupportCleanup.size)return;
   const ids=[...mdpdSupportCleanup];if(ids.length>100){toast('Select at most 100 tickets.',true);return;}
   if(!window.confirm('Permanently delete '+ids.length+' selected tickets and their conversations? This cannot be undone.'))return;
   clean.disabled=true;mdpdSupportBusy=true;
   const account=S.user.id;
   try{await mdpdSupportDelete('support-clean',{ids:ids.join(','),confirm:'DELETE'},account,ids);}
   catch(err){toast(err.message,true);if(clean.isConnected)clean.disabled=false;}
   finally{mdpdSupportBusy=false;}
   return;
  }
  const select=e.target.closest?.('[data-support-select]');if(select){mdpdSupportSelected=select.dataset.supportSelect;render();return;}
  const refresh=e.target.closest?.('[data-support-refresh]');if(refresh){refresh.disabled=true;await mdpdReloadSupport(S.user.id);if(refresh.isConnected)refresh.disabled=false;}
 });
 document.addEventListener('change',e=>{if(e.target.matches('[data-support-filter]')){mdpdSupportFilter=e.target.value;mdpdSupportSelected=null;render();}else if(e.target.matches('[data-support-clean-id]')){const id=e.target.dataset.supportCleanId;if(e.target.checked&&mdpdSupportCleanup.size<100)mdpdSupportCleanup.add(id);else mdpdSupportCleanup.delete(id);render();}});
 document.addEventListener('input',e=>{
  if(e.target.matches('[data-support-search]')){mdpdSupportSearch=e.target.value;const pos=e.target.selectionStart;render();const next=document.querySelector('[data-support-search]');next?.focus();if(next&&pos!==null)next.setSelectionRange(pos,pos);}
  if(e.target.matches('[data-support-account-search]')){const q=e.target.value.trim().toLowerCase();for(const row of document.querySelectorAll('[data-support-account]'))row.hidden=!row.dataset.supportAccount.includes(q);}
 });
 document.addEventListener('submit',async e=>{
  const f=e.target;if(!f.matches('form[data-endpoint^="support-"]'))return;
  e.preventDefault();e.stopImmediatePropagation();
  const endpoint=f.dataset.endpoint,isDelete=['support-close','support-delete'].includes(endpoint);
  if(isDelete&&(mdpdSupportBusy||!window.confirm('Permanently delete this ticket and its conversation? This cannot be undone.')))return;
  const data=Object.fromEntries(new FormData(f));const button=f.querySelector('button[type="submit"]');if(button)button.disabled=true;
  try{
   if(isDelete){mdpdSupportBusy=true;try{await mdpdSupportDelete(endpoint,data,S.user.id,[data.id]);}finally{mdpdSupportBusy=false;}return;}
   await api(endpoint,data);
   if(endpoint==='support-access'){const result=await api('support-read',{});const next=mdpdSupportState(result);if(typeof next?.allowed==='boolean'){S.support_desk=next;render();}}
   else {if(endpoint==='support-claim'&&mdpdSupportFilter==='pending')mdpdSupportFilter='open';await mdpdReloadSupport(S.user.id);}
  }catch(err){const error=f.querySelector('.formerror');if(error)error.textContent=err.message;else toast(err.message,true);if(button?.isConnected)button.disabled=false;}
 },true);
}
