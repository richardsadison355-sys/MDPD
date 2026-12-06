const rideFields=[["session_date","Session date","date"],["start","Start time","time"],["end","End time","time"],["timezone","Time zone","text"],["location","Meeting location / patrol area","text"],["unit","Assigned unit / vehicle","text"],["objectives","Training objectives","area"],["activities","Activities and scenarios","area"],["observations","Performance observations","area"],["coaching","Coaching and follow-up","area"],["outcome","Session outcome","text"]];
const activityFields=[["session_date","Activity date","date"],["start","Shift start","time"],["end","Shift end","time"],["timezone","Time zone","text"],["unit","Unit / assignment","text"],["area","Patrol area","text"],["references","Fictional incident / CAD references","area"],["summary","Activity summary","area"],["outcome","Outcomes and follow-up","area"]];
function personnelFields(schema){return schema.map(([k,l,t])=>'<label for="pu-'+k+'">'+esc(l)+'</label>'+(t==='area'?'<textarea id="pu-'+k+'" name="'+k+'" required maxlength="3000" rows="4"></textarea>':'<input id="pu-'+k+'" name="'+k+'" type="'+t+'" required maxlength="300">')).join('')+'<label class="division-certify"><input type="checkbox" name="certify" value="yes" required> I certify this record is accurate and contains fictional roleplay information only.</label><div class="formerror" role="alert"></div>'}
function personnelDetails(r,schema){return schema.map(([k,l])=>'<h4>'+esc(l)+'</h4><p class="pre">'+esc(r.details[k]||'—')+'</p>').join('')}
function rideRecords(records){return (records||[]).map(r=>'<details class="card"><summary><strong>RA-'+esc(r.id)+' · '+esc(r.recipient)+'</strong> <span class="tag">'+esc(r.signature_status||'Legacy record')+'</span></summary><p>FTO: '+esc(r.author_name)+' · '+esc(r.created)+'</p>'+personnelDetails(r,rideFields)+'<p>Discord notification: '+esc(r.dm_status)+'</p><h4>Recipient signature</h4><p>'+esc(r.signature_status||'Legacy record')+'</p>'+(r.signed_by?'<p>Signed by '+esc(r.signed_by)+' · '+esc(r.signed_at)+'</p>':r.can_sign?'<form data-endpoint="personnel-ride-sign" data-id="'+esc(r.id)+'"><label class="division-certify"><input type="checkbox" name="certify" value="yes" required> I acknowledge reviewing this record.</label><div class="formerror"></div><button class="primary" type="submit">Sign ride-along</button></form>':'')+'</details>').join('')||'<p>No ride-along records.</p>'}
const rideStages=[
 ['Personnel','Identify the participating officer and confirm the correct account.'],
 ['Session details','Document the date, times, time zone, location and assigned unit.'],
 ['Training activity','Record the learning objectives and roleplay activities completed.'],
 ['Evaluation','Summarize performance, coaching and the final outcome.'],
 ['Review & sign','Review your entries before sending the record for acknowledgment.']
];
function rideWizardFields(keys){
 const hints={session_date:'Use the date the ride-along began.',start:'Actual start time.',end:'Actual end time; if the session crossed midnight, clarify in activities.',timezone:'Example: Eastern Time (ET).',location:'Example: MDPD HQ / assigned patrol area.',unit:'Unit call sign and vehicle used.',objectives:'Describe the intended learning goals and topics to observe.',activities:'Summarize briefings, supervised roleplay scenarios and activities in order.',observations:'Record specific strengths and areas for improvement using objective examples.',coaching:'Document feedback, corrections and any recommended follow-up training.',outcome:'Summarize the outcome without implying an automatic promotion or certification.'};
 return rideFields.filter(([k])=>keys.includes(k)).map(([k,l,t])=>'<div class="ride-field"><label for="ride-'+k+'">'+esc(l)+' <span aria-hidden="true">*</span></label><small>'+esc(hints[k])+'</small>'+(t==='area'?'<textarea id="ride-'+k+'" name="'+k+'" required maxlength="3000" rows="5"></textarea>':'<input id="ride-'+k+'" name="'+k+'" type="'+t+'" required maxlength="300">')+'</div>').join('');
}
function rideWizardSection(i,body){
 return '<section class="ride-stage" data-ride-stage="'+i+'"'+(i?' hidden':'')+'><div class="ride-stage-title"><small>STEP '+String(i+1).padStart(2,'0')+' / 05</small><h3>'+esc(rideStages[i][0])+'</h3><p>'+esc(rideStages[i][1])+'</p></div>'+body+'</section>';
}
function rideWizard(a){
 const opts=(a.people||[]).map(p=>'<option value="'+esc(p.id)+'">'+esc((p.display_name||p.fivem)+' / '+p.rank+' / '+p.callsign)+'</option>').join('');
 return '<dialog id="ride-create" class="ride-modal ride-wizard-modal" aria-labelledby="ride-wizard-title"><section class="card ride-wizard"><header class="ride-wizard-header"><img src="/mdpd-official-logo.png" alt="MDPD portal logo"><div><small>ATLANTIC COAST ROLEPLAY · FIELD TRAINING OPERATIONS</small><h2 id="ride-wizard-title">Ride-Along Evaluation</h2><p>Official departmental personnel record</p></div><button type="button" data-ride-close aria-label="Close ride-along form">Close</button></header>'+
 '<form data-endpoint="personnel-ride-create" class="ride-wizard-form"><div class="ride-progress"><div class="ride-progress-label"><strong data-ride-step-label>Step 1 of 5</strong><span data-ride-percent>20%</span></div><progress max="5" value="1" aria-label="Ride-along form progress"></progress><ol class="ride-step-list">'+rideStages.map(([name],i)=>'<li data-ride-indicator="'+i+'"'+(!i?' aria-current="step"':'')+'><span>'+String(i+1).padStart(2,'0')+'</span>'+esc(name)+'</li>').join('')+'</ol></div>'+
 rideWizardSection(0,'<div class="ride-instructor"><small>SUBMITTING INSTRUCTOR</small><strong>'+esc((S.user.display_name||S.user.fivem)+' · '+S.user.rank+' · '+S.user.callsign)+'</strong><span>Automatically recorded from your signed-in account.</span></div><div class="ride-field"><label for="ride-recipient-mode">Recipient method</label><select id="ride-recipient-mode"><option value="account">Existing personnel account</option><option value="discord">Discord user ID only</option></select></div><div data-ride-account><div class="ride-field"><label for="ride-target">Officer account *</label><select id="ride-target" name="target_id" required><option value="">Select an officer</option>'+opts+'</select><small>Use a linked account to request a Discord signature notification. Unlinked accounts can sign in the portal.</small></div></div><div data-ride-discord hidden><div class="ride-field"><label for="ride-discord-id">Discord user ID *</label><input id="ride-discord-id" name="discord_id" inputmode="numeric" pattern="[0-9]{15,22}" maxlength="22" autocomplete="off" disabled><small>Copy the numeric user ID in Discord Developer Mode. Server membership is verified on submission.</small></div></div>')+
 rideWizardSection(1,'<div class="ride-field-grid">'+rideWizardFields(['session_date','start','end','timezone','location','unit'])+'</div>')+
 rideWizardSection(2,rideWizardFields(['objectives','activities']))+
 rideWizardSection(3,rideWizardFields(['observations','coaching','outcome']))+
 rideWizardSection(4,'<div class="ride-review" data-ride-review></div><div class="ride-instructor"><strong>Recipient acknowledgment</strong><span>After submission the record remains Pending Signature until the participating officer acknowledges it. A Discord notification is queued when a verified Discord ID is available.</span></div><label class="division-certify"><input type="checkbox" name="certify" value="yes" required> I certify this record is accurate and contains fictional roleplay information only.</label>')+
 '<div class="formerror" role="alert"></div><footer class="ride-wizard-actions"><button type="button" data-ride-back disabled>Back</button><button type="button" class="primary" data-ride-next>Continue</button><button type="submit" class="primary" data-ride-submit hidden>Submit &amp; request signature</button></footer></form></section></dialog>';
}
function rideProtocol(){
 return '<section class="card ride-protocol"><div class="eyebrow">FIELD TRAINING OPERATIONS</div><h3>Ride-Along Protocol</h3><p class="muted">Suggested workflow for a supervised fictional roleplay session.</p><ol><li><strong>Prepare and brief</strong><p>Confirm the participating officer, meeting location, unit, objectives and applicable departmental rules. Explain the observer role and expectations.</p></li><li><strong>Conduct the session</strong><p>Keep activities within authorized roleplay assignments and supervision. Document the session times, scenarios and learning opportunities.</p></li><li><strong>Debrief and evaluate</strong><p>Discuss strengths, improvements, questions and any follow-up training. Record factual observations and the outcome.</p></li><li><strong>Submit and acknowledge</strong><p>Review the evaluation, certify the record and request the recipient signature. The recipient can review and sign through the portal.</p></li></ol></section>';
}
function rideAlongView(){
 const a=S?.personnel_unit;if(!a)return empty('Access unavailable.');
 const records=a.rides||[],pending=records.filter(r=>r.signature_status==='Pending Signature').length,signed=records.filter(r=>r.signature_status==='Signed').length;
 return heading('Ride Along','Field Training Operations · Personnel evaluations and acknowledgment')+
 '<section class="card ride-dashboard"><div class="ride-dashboard-head"><img src="/mdpd-official-logo.png" alt="MDPD portal logo"><div><div class="eyebrow">OFFICE OF COMMAND STAFF · FTO</div><h3>Ride-Along Center</h3><p>Manage supervised roleplay sessions and evaluation records.</p></div>'+(a.trainer?'<button type="button" class="primary" data-ride-add>＋ Add Ride Along</button>':'')+'</div><div class="ride-metrics"><div><small>Total records</small><strong>'+records.length+'</strong></div><div><small>Pending signature</small><strong>'+pending+'</strong></div><div><small>Signed</small><strong>'+signed+'</strong></div></div></section>'+
 (a.trainer?rideWizard(a):'')+rideProtocol()+'<section class="card"><h3>'+(a.command?'Department ride-alongs':a.trainer?'Assigned and authored ride-alongs':'My ride-alongs')+'</h3>'+rideRecords(records)+'</section>';
}
function setupRideWizard(dialog){
 const f=dialog.querySelector('.ride-wizard-form');if(!f||f.dataset.initialized)return;
 f.dataset.initialized='yes';
 const steps=[...f.querySelectorAll('[data-ride-stage]')],indicators=[...f.querySelectorAll('[data-ride-indicator]')],back=f.querySelector('[data-ride-back]'),next=f.querySelector('[data-ride-next]'),submit=f.querySelector('[data-ride-submit]');
 let index=0;
 const mode=f.querySelector('#ride-recipient-mode'),target=f.elements.namedItem('target_id'),discord=f.elements.namedItem('discord_id');
 function recipientMode(){
  const isDiscord=mode.value==='discord';
  f.querySelector('[data-ride-account]').hidden=isDiscord;f.querySelector('[data-ride-discord]').hidden=!isDiscord;
  target.disabled=isDiscord;target.required=!isDiscord;discord.disabled=!isDiscord;discord.required=isDiscord;
 }
 mode.addEventListener('change',recipientMode);recipientMode();
 function review(){
  const list=document.createElement('dl');
  const add=(label,value)=>{const dt=document.createElement('dt'),dd=document.createElement('dd');dt.textContent=label;dd.textContent=value||'—';list.append(dt,dd)};
  add('Participating officer',mode.value==='discord'?'Discord ID '+discord.value:target.selectedOptions[0]?.textContent);
  for(const [key,label] of rideFields)add(label,f.elements.namedItem(key).value.trim());
  f.querySelector('[data-ride-review]').replaceChildren(list);
 }
 function show(i,focus=false){
  index=i;steps.forEach((el,j)=>el.hidden=j!==i);
  indicators.forEach((el,j)=>{if(j===i)el.setAttribute('aria-current','step');else el.removeAttribute('aria-current');el.classList.toggle('complete',j<i)});
  f.querySelector('progress').value=i+1;f.querySelector('[data-ride-step-label]').textContent='Step '+(i+1)+' of '+steps.length;f.querySelector('[data-ride-percent]').textContent=Math.round((i+1)/steps.length*100)+'%';
  back.disabled=i===0;next.hidden=i===steps.length-1;submit.hidden=!next.hidden;
  if(i===steps.length-1)review();
  if(focus){dialog.scrollTop=0;steps[i].querySelector('h3')?.setAttribute('tabindex','-1');steps[i].querySelector('h3')?.focus({preventScroll:true})}
 }
 function validate(i){
  for(const el of steps[i].querySelectorAll('input,select,textarea')){
   if(el.disabled)continue;
   if(el.required&&typeof el.value==='string'&&el.type!=='checkbox'&&!el.value.trim()){
    el.setCustomValidity('Complete this field.');el.reportValidity();el.setCustomValidity('');return false;
   }
   if(!el.reportValidity())return false;
  }
  return true;
 }
 back.onclick=()=>{if(index>0)show(index-1,true)};
 next.onclick=()=>{if(validate(index)&&index<steps.length-1)show(index+1,true)};
 f.addEventListener('invalid',e=>{const j=steps.findIndex(s=>s.contains(e.target));if(j>=0&&j!==index)show(j)},true);
 f.addEventListener('keydown',e=>{if(e.key==='Enter'&&e.target.tagName==='INPUT'&&e.target.type!=='checkbox'&&index<steps.length-1){e.preventDefault();next.click()}});
 f.addEventListener('submit',e=>{
  if(index!==steps.length-1){e.preventDefault();e.stopImmediatePropagation();if(validate(index))show(index+1,true);return}
  for(let i=0;i<steps.length;i++){show(i);if(!validate(i)){e.preventDefault();e.stopImmediatePropagation();return}}
  show(steps.length-1);
 },true);
 show(0);
}
function activityRecords(records,review=false){return (records||[]).map(r=>'<details class="card"><summary><strong>AL-'+esc(r.id)+' · '+esc(r.author_name)+' · '+esc(r.status)+'</strong></summary>'+personnelDetails(r,activityFields)+(r.review_note?'<h4>Command decision</h4><p>'+esc(r.reviewer)+'</p><p class="pre">'+esc(r.review_note)+'</p>':'')+(review&&r.status==='Pending Review'&&Number(r.user_id)!==Number(S.user.id)?'<form data-endpoint="personnel-log-review" data-id="'+esc(r.id)+'"><label>Decision<select name="decision" required><option value="">Select</option><option>Approved</option><option>Denied</option></select></label><label>Review notes<textarea name="review_note" required minlength="3" maxlength="3000"></textarea></label><div class="formerror"></div><button type="submit" class="primary">Record decision</button></form>':'')+'</details>').join('')||'<p>No activity logs.</p>'}
function activityLogView(){
 const a=S?.personnel_unit;if(!a)return empty('Access unavailable.');
 return heading('Activity Log','Your private shift records')+'<section class="card division-application"><h2>New activity log</h2><p>'+esc(S.user.display_name||S.user.fivem)+' / '+esc(S.user.rank)+' / '+esc(S.user.callsign)+'</p><p>Only you and Captain+ can view submitted logs.</p><form data-endpoint="personnel-log-create"><h3>01 · Shift details and activity</h3>'+personnelFields(activityFields)+'<button type="submit" class="primary">Submit for command approval</button></form></section><section class="card"><h3>My submitted activity logs</h3>'+activityRecords(a.logs)+'</section>';
}
function activityLogReviewView(){return S?.personnel_unit?.command?heading('Activity Log Review','Captain+ private approval queue')+activityRecords(S.personnel_unit.queue,true):empty('Captain+ required.')}
function personnelFileAdditions(){const a=S?.personnel_unit;return a?'<section class="card"><h2>My ride-along records</h2>'+rideRecords(a.my_rides)+'</section><section class="card"><h2>My activity logs</h2>'+activityRecords(a.logs)+'</section>':''}

document.addEventListener('click',e=>{if(e.target.closest?.('[data-ride-add]')){const d=document.getElementById('ride-create');if(d){setupRideWizard(d);d.showModal()}}if(e.target.closest?.('[data-ride-close]')){const d=document.getElementById('ride-create');if(d?.open)d.close()}});
function rideSignatureNotice(){const id=new URLSearchParams(location.search).get('ride_sign');if(!id||!S?.personnel_unit)return '';const r=(S.personnel_unit.my_rides||[]).find(x=>String(x.id)===id);return '<section class="card"><h3>Ride-along signature request</h3>'+(r?rideRecords([r]):'<p>Sign in with the verified recipient account to view this request.</p>')+'</section>'}
function loaStatus(r){const today=new Date().toISOString().slice(0,10);return r.status==='Approved'?(today>=r.return_date?'Completed':today>=r.start?'Active LOA':'Approved'):r.status}
function loaRecords(records,review=false){return (records||[]).map(r=>'<details class="card"><summary><strong>'+(r.source==='Manual'?'MLOA-':'LOA-')+esc(r.id)+' · '+esc(r.author)+' · '+esc(loaStatus(r))+'</strong></summary><p>Leave: '+esc(r.start)+' through return '+esc(r.return_date)+'</p>'+(r.source==='Manual'?'<p><strong>Command-entered LOA</strong> · '+esc(r.leave_type)+(r.discord_id?' · Discord ID '+esc(r.discord_id):'')+'</p>':'')+'<h4>Reason</h4><p class="pre">'+esc(r.reason)+'</p>'+(r.source==='Manual'?'<h4>Contact arrangements</h4><p class="pre">'+esc(r.contact_plan||'None recorded')+'</p><h4>Return-to-duty instructions</h4><p class="pre">'+esc(r.return_plan||'None recorded')+'</p>':'')+(r.note?'<h4>Command authorization</h4><p>'+esc(r.reviewer)+' · '+esc(r.reviewed||'')+'</p><p class="pre">'+esc(r.note)+'</p>':'')+(review&&r.status==='Pending'&&Number(r.user_id)!==Number(S.user.id)?'<form data-endpoint="personnel-loa-review" data-id="'+esc(r.id)+'"><label>Decision<select name="decision" required><option value="">Select</option><option>Approved</option><option>Denied</option></select></label><label>Decision notes<textarea name="note" required minlength="3" maxlength="3000"></textarea></label><div class="formerror"></div><button class="primary" type="submit">Record decision</button></form>':'')+'</details>').join('')||'<p>No leave requests.</p>'}
const loaWizardSteps=['Personnel information','Leave dates','Reason for leave','Review & submit'];
function loaWizardSection(i,description,body){
 return '<section class="ride-stage" data-loa-stage="'+i+'"'+(i?' hidden':'')+'><div class="ride-stage-title"><small>STEP '+String(i+1).padStart(2,'0')+' / 04</small><h3>'+esc(loaWizardSteps[i])+'</h3><p>'+esc(description)+'</p></div>'+body+'</section>';
}
function loaRequestWizard(){
 const u=S.user;
 return '<dialog id="loa-request-dialog" class="ride-modal ride-wizard-modal loa-wizard-modal" aria-labelledby="loa-request-title"><section class="card ride-wizard"><header class="ride-wizard-header"><img src="/mdpd-official-logo.png" alt="MDPD logo"><div><small>ATLANTIC COAST ROLEPLAY · PERSONNEL SERVICES</small><h2 id="loa-request-title">Leave of Absence Request</h2><p>Private departmental personnel record</p></div><button type="button" data-loa-close aria-label="Close leave request">Close</button></header><form data-endpoint="personnel-loa-create" class="ride-wizard-form loa-request-form" novalidate><div class="ride-progress"><div class="ride-progress-label"><strong data-loa-step-label>Step 1 of 4</strong><span data-loa-percent>25%</span></div><progress value="1" max="4" aria-label="Leave request progress"></progress><ol class="ride-step-list loa-step-list">'+loaWizardSteps.map((name,i)=>'<li data-loa-indicator="'+i+'"'+(i===0?' aria-current="step"':'')+'><span>'+String(i+1).padStart(2,'0')+'</span>'+esc(name)+'</li>').join('')+'</ol></div>'+
 loaWizardSection(0,'Confirm your personnel details. Your request is automatically linked to your signed-in account.','<div class="ride-instructor"><small>REQUESTING PERSONNEL</small><strong>'+esc(u.display_name||u.fivem)+'</strong><span>'+esc(u.rank)+' · '+esc(u.callsign)+'</span></div><p>Leave requests require command review. Submitting this form does not automatically authorize an absence.</p>')+
 loaWizardSection(1,'Choose the first day of leave and the date you expect to return to duty.','<div class="ride-field-grid"><div class="ride-field"><label for="loa-start">Start date *</label><input id="loa-start" name="start" type="date" required></div><div class="ride-field"><label for="loa-return">Return-to-duty date *</label><input id="loa-return" name="return_date" type="date" required><small>The return date must be after your start date.</small></div></div><div class="ride-instructor" data-loa-duration aria-live="polite">Select both dates to calculate your leave duration.</div>')+
 loaWizardSection(2,'Provide a brief explanation of your requested absence and any relevant roleplay information.','<div class="ride-field"><label for="loa-reason">Reason / additional information *</label><textarea id="loa-reason" name="reason" required minlength="3" maxlength="3000" rows="6" placeholder="Explain your requested leave and any relevant return-to-duty information."></textarea><small>Only provide information necessary for command review. Avoid sensitive medical or personal details.</small><small data-loa-count aria-live="polite">0 / 3000 characters</small></div>')+
 loaWizardSection(3,'Check all information before submitting your request for command review.','<div class="ride-review" data-loa-review></div><div class="ride-instructor"><strong>Pending command review</strong><span>Track your request and the command decision in My Requests. Existing approved or pending leave cannot overlap.</span></div><label class="division-certify"><input type="checkbox" required data-loa-confirm> I confirm the information is accurate and understand that this request is not an approval.</label>')+
 '<div class="formerror" role="alert"></div><footer class="ride-wizard-actions"><button type="button" data-loa-back disabled>Back</button><button type="button" class="primary" data-loa-next>Continue</button><button type="submit" class="primary" data-loa-submit hidden>Submit LOA request</button></footer></form></section></dialog>';
}
function loaPersonnelView(){
 const records=S.personnel_unit?.loa||[],count=status=>records.filter(r=>loaStatus(r)===status).length;
 return heading('LOA Personnel','Private leave of absence requests')+'<section class="card ride-dashboard"><div class="ride-dashboard-head"><img src="/mdpd-official-logo.png" alt="MDPD logo"><div><div class="eyebrow">PERSONNEL SERVICES · LEAVE MANAGEMENT</div><h3>Leave of Absence Center</h3><p>Submit a new leave request or check your existing records.</p></div><button type="button" class="primary" data-loa-open>＋ Request Leave of Absence</button></div><div class="ride-metrics"><div><small>Pending review</small><strong>'+count('Pending')+'</strong></div><div><small>Active LOA</small><strong>'+count('Active LOA')+'</strong></div><div><small>Scheduled</small><strong>'+count('Approved')+'</strong></div></div></section>'+loaRequestWizard()+'<section class="card"><h3>My Requests</h3>'+loaRecords(records)+'</section>';
}
function loaDuration(start,end){
 if(!start||!end)return 0;
 const days=(Date.parse(end+'T00:00:00Z')-Date.parse(start+'T00:00:00Z'))/86400000;
 return Number.isFinite(days)&&days>0?days:0;
}
function setupLoaRequestWizard(dialog){
 const f=dialog.querySelector('.loa-request-form');if(!f||f.dataset.initialized)return;f.dataset.initialized='yes';
 const steps=[...f.querySelectorAll('[data-loa-stage]')],indicators=[...f.querySelectorAll('[data-loa-indicator]')],back=f.querySelector('[data-loa-back]'),next=f.querySelector('[data-loa-next]'),submit=f.querySelector('[data-loa-submit]'),start=f.elements.namedItem('start'),end=f.elements.namedItem('return_date'),reason=f.elements.namedItem('reason');let index=0;
 const days=()=>loaDuration(start.value,end.value);
 function dates(){end.setCustomValidity(start.value&&end.value&&!days()?'Return date must follow start date.':'');f.querySelector('[data-loa-duration]').textContent=days()?days()+' calendar day'+(days()===1?'':'s')+' of leave (return date excluded).':'Select a start date and a later return date.';}
 function review(){const list=document.createElement('dl');for(const [label,value] of [['Personnel',(S.user.display_name||S.user.fivem)+' · '+S.user.rank+' · '+S.user.callsign],['Start date',start.value],['Return date',end.value],['Leave duration',days()+' calendar days'],['Reason',reason.value.trim()]]){const dt=document.createElement('dt'),dd=document.createElement('dd');dt.textContent=label;dd.textContent=value;list.append(dt,dd)}f.querySelector('[data-loa-review]').replaceChildren(list);}
 function show(i,focus=false){index=i;steps.forEach((step,j)=>step.hidden=j!==i);indicators.forEach((el,j)=>{if(j===i)el.setAttribute('aria-current','step');else el.removeAttribute('aria-current');el.classList.toggle('complete',j<i)});f.querySelector('progress').value=i+1;f.querySelector('[data-loa-step-label]').textContent='Step '+(i+1)+' of 4';f.querySelector('[data-loa-percent]').textContent=(i+1)*25+'%';back.disabled=i===0;next.hidden=i===3;submit.hidden=i!==3;if(i===3)review();if(focus){const title=steps[i].querySelector('h3');title.tabIndex=-1;title.focus({preventScroll:true});dialog.scrollTop=0;}}
 function validate(i){dates();reason.setCustomValidity(reason.value.trim().length<3?'Enter at least three characters of explanation.':'');for(const el of steps[i].querySelectorAll('input,textarea'))if(!el.reportValidity())return false;return true;}
 start.addEventListener('input',dates);end.addEventListener('input',dates);reason.addEventListener('input',()=>{reason.setCustomValidity('');f.querySelector('[data-loa-count]').textContent=reason.value.length+' / 3000 characters';});
 back.onclick=()=>{if(index>0)show(index-1,true)};next.onclick=()=>{if(validate(index)&&index<3)show(index+1,true)};
 f.addEventListener('keydown',e=>{if(e.key==='Enter'&&e.target.tagName==='INPUT'&&e.target.type!=='checkbox'&&index<3){e.preventDefault();next.click()}});
 f.addEventListener('submit',e=>{if(index!==3){e.preventDefault();e.stopImmediatePropagation();if(validate(index))show(index+1,true);return;}for(let i=0;i<4;i++){show(i);if(!validate(i)){e.preventDefault();e.stopImmediatePropagation();return;}}show(3);},true);
 show(0);dates();
}
document.addEventListener('click',e=>{
 if(e.target.closest?.('[data-loa-open]')){const d=document.getElementById('loa-request-dialog');if(d&&!d.open){setupLoaRequestWizard(d);d.showModal();}}
 if(e.target.closest?.('[data-loa-close]'))document.getElementById('loa-request-dialog')?.close();
});

function manualLoaForm(){
 const options=(S.personnel_unit.loa_people||[]).map(p=>'<option value="'+esc(p.id)+'">'+esc((p.display_name||p.fivem)+' · '+p.rank+' · '+p.callsign)+'</option>').join('');
 return '<dialog id="manual-loa-dialog" class="ride-modal manual-loa-modal"><section class="card"><header class="recruitment-banner manual-loa-header"><div class="recruitment-brand">'+brand()+'</div><div class="eyebrow">OFFICE OF COMMAND STAFF · PERSONNEL SERVICES</div><h2>Manual Leave of Absence</h2><p>Official departmental record · Command authorization</p><button type="button" data-manual-loa-close class="manual-loa-close" aria-label="Close manual LOA form">Close</button></header><form data-endpoint="personnel-loa-manual" class="manual-loa-form"><p class="muted">Create an approved leave record for a member. This records the authorization immediately; it does not change Discord roles.</p><h3>01 · Personnel identification</h3><label>Recipient method<select name="recipient_mode" id="manual-loa-mode" required><option value="account">Existing portal account</option><option value="discord">Discord user ID / no portal account</option></select></label><div id="manual-loa-account"><label>Personnel account<select name="target_id" required><option value="">Select personnel</option>'+options+'</select></label></div><div id="manual-loa-discord" hidden><label>Discord user ID<input name="discord_id" inputmode="numeric" pattern="[0-9]{15,22}" placeholder="Enter numeric Discord user ID" disabled></label><p class="muted">The bot checks server membership. If the member later links this Discord account, the record becomes visible in their LOA Personnel history.</p></div><h3>02 · Leave details</h3><div class="formgrid"><label>Start date<input name="start" type="date" required></label><label>Return-to-duty date<input name="return_date" type="date" required></label></div><label>Leave category<select name="leave_type" required><option value="">Select category</option><option>Personal</option><option>Scheduled absence</option><option>Emergency</option><option>Administrative</option><option>Other</option></select></label><label>Reason / summary<textarea name="reason" minlength="3" maxlength="3000" required rows="4" placeholder="Record the necessary roleplay leave details; avoid sensitive personal information."></textarea></label><h3>03 · Leave conditions</h3><label>Contact arrangements (optional)<textarea name="contact_plan" maxlength="1000" rows="3" placeholder="Preferred contact method or availability during leave"></textarea></label><label>Return-to-duty instructions (optional)<textarea name="return_plan" maxlength="1000" rows="3" placeholder="Check-in requirements or return briefing"></textarea></label><h3>04 · Command authorization</h3><p>Authorizing officer: '+esc((S.user.display_name||S.user.fivem)+' · '+S.user.rank+' · '+S.user.callsign)+'</p><label>Authorization / review notes<textarea name="note" minlength="3" maxlength="3000" required rows="4"></textarea></label><label class="division-certify"><input type="checkbox" name="certify" value="yes" required> I confirm that I am authorizing this leave on behalf of Command Staff.</label><div class="formerror" role="alert"></div><div class="actions"><button type="button" data-manual-loa-close>Cancel</button><button class="primary" type="submit">Authorize &amp; save manual LOA</button></div></form></section></dialog>';
}
function loaManagementView(){
 if(!S.personnel_unit?.command)return empty('Captain+ required.');
 const records=S.personnel_unit.loa_queue||[],count=status=>records.filter(r=>loaStatus(r)===status).length;
 return heading('LOA Management','Captain+ · Leave approval and history')+'<section class="card"><div class="recruitment-review-summary"><div><small>Pending</small><strong>'+count('Pending')+'</strong></div><div><small>Active LOA</small><strong>'+count('Active LOA')+'</strong></div><div><small>Scheduled</small><strong>'+count('Approved')+'</strong></div></div><p class="muted">Manage submitted leave requests and command-entered authorizations.</p><button type="button" class="primary" data-manual-loa-add>＋ Add Manual LOA</button></section>'+manualLoaForm()+loaRecords(records,true);
}
document.addEventListener('click',e=>{
 if(e.target.closest?.('[data-manual-loa-add]'))document.getElementById('manual-loa-dialog')?.showModal();
 if(e.target.closest?.('[data-manual-loa-close]'))document.getElementById('manual-loa-dialog')?.close();
});
document.addEventListener('change',e=>{
 if(e.target.id!=='manual-loa-mode')return;
 const account=document.getElementById('manual-loa-account'),discord=document.getElementById('manual-loa-discord'),useDiscord=e.target.value==='discord';
 account.hidden=useDiscord;discord.hidden=!useDiscord;
 account.querySelector('select').disabled=useDiscord;account.querySelector('select').required=!useDiscord;
 discord.querySelector('input').disabled=!useDiscord;discord.querySelector('input').required=useDiscord;
});
