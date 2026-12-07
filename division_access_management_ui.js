/* Commander+ manual division grants. The server enforces the target account's actual rank. */
let mdpdDivisionAccountId='',mdpdDivisionDraft=[],mdpdDivisionAccountOwner=null;
function mdpdDivisionAccessPanel(){
 const a=S?.division_access_management;if(!a?.allowed)return '';
 const owner=String(S.user.id);
 if(mdpdDivisionAccountOwner!==owner){mdpdDivisionAccountOwner=owner;mdpdDivisionAccountId='';mdpdDivisionDraft=[];}
 const accounts=a.accounts||[],selected=accounts.find(p=>String(p.id)===mdpdDivisionAccountId);
 const options=accounts.map(p=>'<option value="'+esc(p.id)+'" '+(String(p.id)===mdpdDivisionAccountId?'selected':'')+' '+(!p.active?'disabled':'')+'>'+esc((p.display_name||p.username)+' · '+p.rank+(p.manual?' · Manual':' · Automatic'))+'</option>').join('');
 const choices=selected?(a.catalog||[]).map(d=>'<label class="division-access-choice"><input type="checkbox" data-division-grant="'+esc(d.id)+'" '+(mdpdDivisionDraft.includes(d.id)?'checked':'')+' '+(!mdpdDivisionDraft.includes(d.id)&&mdpdDivisionDraft.length>=selected.limit?'disabled':'')+'><span>'+esc(d.name)+'</span></label>').join(''):'';
 return '<section class="card division-access-management"><div class="eyebrow">OFFICE OF COMMAND STAFF</div><h3>Division Access Management</h3><p>Assign website division access to any active personnel account. Below Lieutenant: maximum 2 divisions. Lieutenant+: up to all 5. Manual assignments replace automatic Discord/application access for that account; Discord roles are not changed.</p><label>Personnel account<select data-division-account><option value="">Select an account</option>'+options+'</select></label>'+
 (selected?'<div class="division-access-summary"><strong>'+esc(selected.display_name||selected.username)+'</strong><span>'+esc(selected.rank)+' · '+(selected.manual?'Manual access':'Automatic access')+'</span><span>'+mdpdDivisionDraft.length+' / '+selected.limit+' selected</span></div><div class="division-access-choices">'+choices+'</div><div class="actions">'+(selected.limit===5?'<button type="button" data-division-all>Select all divisions</button>':'')+'<button type="button" data-division-clear>Clear selection</button><button type="button" class="primary" data-division-save>Save division access</button>'+(selected.manual?'<button type="button" data-division-auto>Restore automatic access</button>':'')+'</div><p class="muted">Saving an empty manual selection removes all website division access. Restoring automatic access returns the account to the Discord/application rules.</p><p data-division-access-status role="status"></p>':'')+'</section>';
}
function mdpdDivisionManagementData(r){return [r,r?.result,r?.data,r?.division_access_management,r?.state?.division_access_management,r?.result?.division_access_management].find(v=>typeof v?.allowed==='boolean'&&Array.isArray(v.accounts));}
if(typeof document!=='undefined'){
 document.addEventListener('change',e=>{
  if(e.target.matches('[data-division-account]')){
   mdpdDivisionAccountId=e.target.value;const a=S.division_access_management.accounts.find(p=>String(p.id)===mdpdDivisionAccountId);mdpdDivisionDraft=[...(a?.divisions||[])];render();
  }else if(e.target.matches('[data-division-grant]')){
   const a=S.division_access_management.accounts.find(p=>String(p.id)===mdpdDivisionAccountId);if(!a)return;
   const key=e.target.dataset.divisionGrant;
   if(e.target.checked&&mdpdDivisionDraft.length<a.limit&&!mdpdDivisionDraft.includes(key))mdpdDivisionDraft.push(key);
   if(!e.target.checked)mdpdDivisionDraft=mdpdDivisionDraft.filter(k=>k!==key);render();
  }
 });
 document.addEventListener('click',async e=>{
  const b=e.target.closest?.('[data-division-all],[data-division-clear],[data-division-save],[data-division-auto]');if(!b)return;
  const d=S?.division_access_management;if(!d?.allowed)return;
  const a=d.accounts.find(p=>String(p.id)===mdpdDivisionAccountId);if(!a)return;
  if(b.hasAttribute('data-division-all')){if(a.limit===5){mdpdDivisionDraft=d.catalog.map(x=>x.id);render();}return;}
  if(b.hasAttribute('data-division-clear')){mdpdDivisionDraft=[];render();return;}
  const mode=b.hasAttribute('data-division-auto')?'automatic':'manual',keys=[...mdpdDivisionDraft];
  if(mode==='manual'&&keys.length>a.limit){toast('Division limit exceeded.',true);return;}
  if(!window.confirm(mode==='automatic'?'Restore automatic Discord/application access?':'Replace website division access for '+a.username+' with '+keys.length+' selected division(s)?'))return;
  const owner=String(S.user.id);b.disabled=true;
  try{
   const r=await api('division-access-set',{id:a.id,mode,divisions:keys});
   if(!S?.user||String(S.user.id)!==owner)return;
   let next=mdpdDivisionManagementData(r);
   if(!next)next=mdpdDivisionManagementData(await api('division-access-read',{}));
   if(!next)throw Error('Saved, but could not refresh division access. Reload Account Management.');
   S.division_access_management=next;const updated=next.accounts.find(p=>String(p.id)===mdpdDivisionAccountId);mdpdDivisionDraft=[...(updated?.divisions||[])];render();toast('Division access saved.');if(String(a.id)===owner)toast('Refresh your portal to update your own division list.');
  }catch(err){const status=document.querySelector('[data-division-access-status]');if(status)status.textContent=err.message;toast(err.message,true);if(b.isConnected)b.disabled=false;}
 });
}
