function divisionCatalog(){
 const d=S?.division_list,a=S?.division_applications;
 const unlocked=d?.divisions||[], catalog=d?.catalog||a?.templates||[];
 return [...new Map([...catalog,...unlocked].map(x=>[x.id,x])).values()];
}
function divisionCenterView(){
 const d=S?.division_list;
 if(d?.eligible===false&&!d.command)return heading('Division List','Officer rank or higher required')+'<section class="card"><p>Reach Officer rank to apply for a division.</p></section>';
 const cards=divisionCatalog().map(x=>{
  const unlocked=(d?.divisions||[]).some(y=>y.id===x.id);
  const record=(S?.division_applications?.records||[]).find(r=>r.division===x.id);
  return '<button type="button" class="division-tile" data-division-open="'+esc(x.id)+'"><span>'+esc(unlocked?'AUTHORIZED DIVISION':record?.status==='Approved'?'DISCORD ROLE REQUIRED':record?.status||'APPLICATION REQUIRED')+'</span><strong>'+esc(x.name)+'</strong><small>'+(unlocked?'Open SOPs, command and forms →':'Open application →')+'</small></button>';
 }).join('');
 return heading('Division List','Select a division to apply or view approved resources')+'<div id="division-workspace"><section class="card"><h3>'+(d?.command?'Command clearance':'Divisional recruitment')+'</h3><p>'+(d?.manual?'Command-assigned website access. Your selected divisions are unlocked; unassigned resources remain restricted.':d?.command?'Captain+ review authority; matching Discord role required for automatic division access':'Apply directly inside a division. An approved application and matching Discord role are required for automatic access.')+'</p></section><div class="division-tiles">'+(cards||'<p>No divisions available for this account.</p>')+'</div></div>';
}
function divisionDetailView(id){
 const x=(S?.division_list?.divisions||[]).find(v=>v.id===id);
 if(!x){
  const t=S?.division_applications?.eligible&&S.division_applications.templates?.find(v=>v.id===id);
  if(!t)return '<p>Division access restricted.</p>';
  const records=(S.division_applications.records||[]).filter(r=>r.division===id);
  const pending=records.some(r=>r.status==='Pending Review'),approved=records.some(r=>r.status==='Approved');
  return '<button type="button" data-division-back>← Back to Division List</button><section class="card"><h2>'+esc(t.name)+'</h2><p>Division resources are locked until your Discord account has the matching division role and, for non-command personnel, an approved application.</p>'+ '<button type="button" class="primary" data-division-apply="'+esc(id)+'">'+(pending||approved||S.division_applications.command?'View application':'Apply to this division')+'</button>'+ (pending?'<p>Application pending command review.</p>':approved?'<p>Application approved. Ask Command Staff to assign the matching Discord division role, then refresh.</p>':'')+records.map(r=>'<p>DA-'+esc(r.id)+' · '+esc(r.status)+' <button type="button" data-division-record="'+esc(r.id)+'">View my application</button></p>').join('')+'</section>';
 }
 const docs=(x.forms||[]).filter(f=>['division-sop','rank-structure'].includes(f.id)).map(f=>'<article class="card"><strong>'+esc(f.title)+'</strong><p><a href="/api/division-pdf/'+esc(x.id)+'/'+esc(f.id)+'.pdf" target="_blank" rel="noopener">Open PDF</a></p></article>').join('');
 return '<button type="button" data-division-back>← Back to Division List</button>' +'<section class="card"><h2>'+esc(x.name)+'</h2><p>Standard operating procedures · Draft for Command approval</p>'+ (x.sop_sections||[]).map(([a,b])=>'<h3>'+esc(a)+'</h3><p>'+esc(b)+'</p>').join('')+'</section><section class="card"><h3>Rank structure & command</h3><p>Captain+ oversight · Division Commander · Assistant Division Commander · Division Supervisor · Certified Member · Trainee</p><p>Proposed positions; appointments not verified.</p></section><div class="division-tiles">'+docs+'</div>'+divisionFormTiles(id);
}
document.addEventListener('click',e=>{const b=e.target.closest('[data-division-open],[data-division-back]');const w=document.getElementById('division-workspace');if(!b||!w)return;e.preventDefault();if(b.hasAttribute('data-division-back')){const temp=document.createElement('div');temp.innerHTML=divisionCenterView();w.replaceWith(temp.querySelector('#division-workspace'));}else w.innerHTML=divisionDetailView(b.dataset.divisionOpen);});

function divisionRecruitmentHeader(t){
 return '<header class="recruitment-banner"><div class="recruitment-brand">'+brand()+'</div><div class="eyebrow">MDPD DIVISION COMMAND · RECRUITMENT</div><h2>'+esc(t.name)+' Application</h2><p>Atlantic Coast Roleplay · Private personnel application</p></header>';
}
function divisionApplicationForm(key){
 const a=S?.division_applications,t=a?.templates?.find(x=>x.id===key);if(!t)return empty('Application unavailable.');
 const previous=(a.records||[]).filter(r=>r.division===key);
 const preview=!!(a.command||(S?.division_list?.divisions||[]).some(x=>x.id===key)||previous.some(r=>['Pending Review','Approved'].includes(r.status)));
 const records=previous.map(r=>'<button type="button" data-division-record="'+esc(r.id)+'">DA-'+esc(r.id)+' · '+esc(r.status)+'</button>').join(' ');
 const back='<button type="button" data-division-open="'+esc(key)+'">← Back to division</button>';
 if(!preview&&(a.attempts||[]).includes(key))return back+'<section class="card recruitment-form">'+divisionRecruitmentHeader(t)+'<p>Your written application has been saved. Resume the next unanswered question.</p><form data-recruitment-step="start"><input type="hidden" name="division" value="'+esc(key)+'"><div class="formerror" role="alert"></div><button type="submit" class="primary">Resume quiz</button></form></section>';
 const written=(ids)=>t.written.filter(x=>ids.includes(x[0])).map(([id,label])=>'<label for="application-'+esc(id)+'">'+esc(label)+'</label><textarea id="application-'+esc(id)+'" name="'+esc(id)+'" required minlength="10" maxlength="3000" rows="4"></textarea>').join('');
 const guide='<section class="recruitment-study"><h3>Division quiz study material</h3><p>Review these recruitment topics before starting your exam. Full divisional resources require approval and the matching Discord division role.</p>'+ (t.study||[]).map(([title,body])=>'<details open><summary><strong>'+esc(title)+'</strong></summary><p>'+esc(body)+'</p></details>').join('')+'<p>Read each question carefully. Eliminate options that conflict with the policies, then select the best remaining answer.</p></section>';
 const stepOne='<h3>Applicant information</h3><p>'+esc(S.user.display_name||S.user.fivem)+' / '+esc(S.user.rank)+' / '+esc(S.user.callsign)+'</p><h3>Experience & availability</h3>'+written(['motivation','experience','availability']);
 const stepTwo='<h3>Professional judgment</h3>'+written(['professionalism','scenario','development'])+'<label class="division-certify"><input type="checkbox" name="certify" value="yes" required> I certify that my application is accurate.</label>';
 const warn='<section class="recruitment-warning" role="note"><h3>Important · Before you start the quiz</h3><p>Once you start the quiz, you cannot return to the written application or any previous question. After each question, make sure the selected answer is the one you want. Confirm it before continuing; locked answers cannot be changed.</p><p>20 questions · one per page · 80% passing score. You may resume the next unanswered question if you leave.</p></section>'+guide+'<label class="division-certify"><input type="checkbox" name="quiz_warning" value="yes" required> I understand that once I start the quiz, I cannot go back or change locked answers.</label>';
 const banner='<div class="recruitment-metrics"><div><strong>02</strong><small>Written steps</small></div><div><strong>20</strong><small>Division quiz questions</small></div><div><strong>80%</strong><small>Required knowledge score</small></div></div>';
 if(preview)return back+'<section class="card division-application recruitment-form">'+divisionRecruitmentHeader(t)+banner+'<p class="recruitment-notice">Read-only application preview.</p>'+records+'<form><fieldset class="recruitment-fields" disabled>'+stepOne+stepTwo+warn+'</fieldset><h3>Division quiz preview · 20 questions</h3>'+(t.questions||[]).map((q,i)=>'<fieldset class="division-question" disabled><legend>'+esc(i+1)+'. '+esc(q[1])+'</legend>'+q[2].map(v=>'<label><input type="radio" disabled> '+esc(v)+'</label>').join('')+'</fieldset>').join('')+'</form></section>';
 return back+'<section class="card division-application recruitment-form">'+divisionRecruitmentHeader(t)+banner+records+'<form data-recruitment-step="start" data-written-stage="1" novalidate><input type="hidden" name="division" value="'+esc(key)+'"><div class="recruitment-stepper"><span data-step-indicator="1" aria-current="step">1 · Experience</span><span data-step-indicator="2">2 · Judgment</span><span data-step-indicator="3">3 · Quiz instructions</span></div><fieldset class="recruitment-fields" data-written-page="1">'+stepOne+'<button type="button" class="primary recruitment-submit" data-written-next="2">Continue to step 2 →</button></fieldset><fieldset class="recruitment-fields" data-written-page="2" hidden>'+stepTwo+'<div class="recruitment-actions"><button type="button" data-written-next="1">← Back to step 1</button><button type="button" class="primary" data-written-next="3">Review quiz instructions →</button></div></fieldset><fieldset class="recruitment-fields" data-written-page="3" hidden>'+warn+'<div class="recruitment-actions"><button type="button" data-written-next="2">← Back to step 2</button><button type="submit" class="primary">Start quiz · Lock written application</button></div></fieldset><div class="formerror" role="alert"></div></form></section>';
}
function recruitmentValidate(f,stage){
 const area=f.querySelector('[data-written-page="'+stage+'"]');if(!area)return true;
 for(const el of area.querySelectorAll('textarea,input[required]')){
  if(el.tagName==='TEXTAREA'&&el.value.trim().length<10){el.setCustomValidity('Enter at least 10 characters.');}
  else el.setCustomValidity('');
  if(!el.reportValidity())return false;
 }
 return true;
}
function recruitmentShowWritten(f,stage){
 for(const field of f.querySelectorAll('[data-written-page]'))field.hidden=field.dataset.writtenPage!==String(stage);
 for(const item of f.querySelectorAll('[data-step-indicator]')){if(item.dataset.stepIndicator===String(stage))item.setAttribute('aria-current','step');else item.removeAttribute('aria-current');}
 f.dataset.writtenStage=String(stage);f.querySelector('[data-written-page="'+stage+'"]')?.scrollIntoView({block:'start'});
}
document.addEventListener('click',e=>{
 const b=e.target.closest('[data-written-next],[data-quiz-eliminate]');if(!b)return;
 const f=b.closest('form');if(!f)return;e.preventDefault();
 if(b.hasAttribute('data-written-next')){
   const next=Number(b.dataset.writtenNext),current=Number(f.dataset.writtenStage);
   if(next>current&&!recruitmentValidate(f,current))return;
   recruitmentShowWritten(f,next);return;
 }
 const option=b.closest('.quiz-option'),radio=option?.querySelector('input[type="radio"]');if(!radio)return;
 const removing=!radio.disabled;
 if(removing&&f.querySelectorAll('input[name="choice"]:not(:disabled)').length<=1)return;
 radio.disabled=removing;if(removing)radio.checked=false;
 option.classList.toggle('eliminated',removing);b.textContent=removing?'Restore option':'Cross out';b.setAttribute('aria-pressed',String(removing));
 const confirm=f.querySelector('[name="answer_confirm"]');if(confirm)confirm.checked=false;
});
document.addEventListener('change',e=>{if(e.target.matches?.('input[name="choice"]')&&e.target.closest('[data-recruitment-step="answer"]')){const c=e.target.form.querySelector('[name="answer_confirm"]');if(c)c.checked=false;}});

function divisionQuizPage(r){
 const t=S?.division_applications?.templates?.find(x=>x.id===r.division);if(!t)return empty('Quiz unavailable.');
 if(r.complete)return '<section class="card recruitment-form">'+divisionRecruitmentHeader(t)+'<div class="recruitment-success"><div class="eyebrow">APPLICATION RECEIVED</div><h2>Thank you for applying!</h2><p>The MDPD Division Command appreciates your interest in '+esc(t.name)+'. Your application and completed quiz have been received and are awaiting command review.</p><p>Reference: <strong>'+esc(r.number)+'</strong></p><p>Respectfully,<br><strong>MDPD DIVISION COMMAND</strong></p><button type="button" data-recruitment-finish>Return to Division List</button></div></section>';
 const q=r.question;
 return '<section class="card recruitment-form">'+divisionRecruitmentHeader(t)+'<div class="recruitment-progress"><strong>Question '+esc(r.position+1)+' of '+esc(r.total)+'</strong><progress max="'+esc(r.total)+'" value="'+esc(r.position)+'"></progress><p>Once you continue, this answer cannot be changed.</p></div><form data-recruitment-step="answer"><input type="hidden" name="division" value="'+esc(r.division)+'"><input type="hidden" name="position" value="'+esc(r.position)+'"><fieldset class="division-question"><legend>'+esc(q[1])+'</legend>'+q[2].map((v,j)=>'<div class="quiz-option"><label><input type="radio" name="choice" value="'+j+'" required><span>'+esc(v)+'</span></label><button type="button" data-quiz-eliminate aria-pressed="false">Cross out</button></div>').join('')+'</fieldset><p class="recruitment-notice">Cross out options you think are incorrect, or restore them before confirming. This does not change your score.</p><label class="division-certify"><input type="checkbox" name="answer_confirm" value="yes" required> I have checked my selection and confirm this is my final answer. I cannot return to this question.</label><div class="formerror" role="alert"></div><button type="submit" class="primary recruitment-submit">'+(r.position+1===r.total?'Submit completed application':'Lock answer & continue →')+'</button></form></section>';
}
document.addEventListener('submit',async e=>{
 const f=e.target;if(!f.matches?.('[data-recruitment-step]'))return;
 e.preventDefault();e.stopImmediatePropagation();if(f.dataset.writtenStage){if(f.dataset.writtenStage!=='3')return;if(!recruitmentValidate(f,3))return;}if(!f.checkValidity()){f.reportValidity();return;}if(f.dataset.busy)return;f.dataset.busy='1';
 const b=f.querySelector('button[type="submit"]'),err=f.querySelector('.formerror');if(b)b.disabled=true;
 const d=Object.fromEntries(new FormData(f)); // capture before any further control changes
 try{
  const r=await api('division-quiz-'+f.dataset.recruitmentStep,d);
  const a=S.division_applications;
  if(r.complete){a.attempts=(a.attempts||[]).filter(k=>k!==r.division);}
  else a.attempts=[...new Set([...(a.attempts||[]),r.division])];
  const w=document.getElementById('division-workspace');if(w&&f.isConnected)w.innerHTML=divisionQuizPage(r);
 }catch(e){if(err)err.textContent=e.message||'Unable to save. Resume your quiz from the division tile.';}
 finally{delete f.dataset.busy;if(b)b.disabled=false;}
},true);
function divisionApplicationRecord(id,reviewMode=false){
 const a=S?.division_applications,r=(reviewMode&&a?.command?a.review_queue:a?.records)?.find(x=>String(x.id)===String(id));if(!r)return empty('Application unavailable.');
 const t=a.templates.find(x=>x.id===r.division);
 const text=t.written.map(([k,l])=>'<h4>'+esc(l)+'</h4><p class="pre">'+esc(r.answers[k]||'')+'</p>').join('');
 const tests=(r.questions||[]).map(([k,l,opts])=>'<h4>'+esc(l)+'</h4><p>'+esc(opts[r.answers['q_'+k]]||'Not answered')+'</p>').join('');
 const can=reviewMode&&a.command&&r.status==='Pending Review'&&Number(r.user_id)!==Number(S.user.id);
 return '<button type="button" '+(reviewMode?'data-application-review-back':'data-division-open="'+esc(r.division)+'"')+'>← Back to applications</button><section class="card division-application"><h2>DA-'+esc(r.id)+' · '+esc(t.name)+'</h2><p>'+esc(r.applicant)+' / '+esc(r.rank)+' / '+esc(r.callsign)+'</p><h3>'+esc(r.status)+' · '+esc(Math.round(r.score*100/(r.score_max||10)))+'%</h3>'+text+'<h3>Knowledge assessment answers</h3>'+tests+(r.review_note?'<h3>Command decision</h3><p>'+esc(r.reviewer)+'</p><p class="pre">'+esc(r.review_note)+'</p>':'')+(can?'<form data-endpoint="division-application-review" data-id="'+esc(r.id)+'"><h3>Command review</h3><label>Decision<select name="decision" required><option value="">Select</option>'+(r.score*5>=(r.score_max||10)*4?'<option>Approved</option>':'')+'<option>Denied</option></select></label><label>Review notes<textarea name="review_note" required minlength="3" maxlength="3000"></textarea></label><div class="formerror"></div><button class="primary" type="submit">Record decision</button></form>':'')+'</section>';
}
document.addEventListener('click',e=>{const b=e.target.closest('[data-division-apply],[data-division-record]');const w=document.getElementById('division-workspace');if(!b||!w)return;e.preventDefault();w.innerHTML=b.hasAttribute('data-division-apply')?divisionApplicationForm(b.dataset.divisionApply):divisionApplicationRecord(b.dataset.divisionRecord);});

function divisionApplicationReviewView(){
 const a=S?.division_applications;if(!a?.command)return empty('Captain+ access required.');
 return heading('Divisional Application Review','Private command recruitment queue')+'<div id="application-review-workspace">'+divisionApplicationQueue()+'</div>';
}
function divisionApplicationQueue(){
 const a=S?.division_applications;if(!a?.command)return empty('Captain+ access required.');
 return '<section class="card"><h3>All submitted applications</h3><p>Only Captain+ can view this queue.</p></section><div class="division-tiles">'+((a.review_queue||[]).map(r=>'<article class="card"><div class="eyebrow">DA-'+esc(r.id)+'</div><h3>'+esc(a.templates.find(t=>t.id===r.division)?.name||r.division)+'</h3><p>'+esc(r.applicant)+' · '+esc(r.rank)+'</p><p>'+esc(r.status)+' · '+esc(Math.round(r.score*100/(r.score_max||10)))+'%</p><button type="button" data-application-review="'+esc(r.id)+'">Review application</button></article>').join('')||'<p>No submitted applications.</p>')+'</div>';
}
function divisionFormTiles(key){
 const fs=S?.division_forms?.templates||[];
 const app=S?.division_applications?.templates?.find(x=>x.id===key);
 const applicationTile=app?'<button type="button" class="division-tile recruitment-tile" data-division-apply="'+esc(key)+'"><span>DIVISION RECRUITMENT</span><strong>Divisional Application</strong><small>View application form →</small></button>':'';
 return '<section class="card"><h3>Account-linked forms</h3><p>Submit a private form under your verified account. Only you and Captain+ can view it.</p><div class="division-tiles">'+applicationTile+fs.filter(t=>t.division===key).map(t=>'<button type="button" class="division-tile" data-form-open="'+esc(t.division+'/'+t.kind)+'"><span>PRIVATE PERSONNEL FORM</span><strong>'+esc(t.title)+'</strong><small>Complete online →</small></button>').join('')+'</div><p><button type="button" data-form-mine>My submitted forms</button></p></section>';
}
function divisionFormEntry(token){
 const t=S?.division_forms?.templates?.find(x=>x.division+'/'+x.kind===token);
 if(!t)return empty('Form unavailable.');
 return '<button type="button" data-division-open="'+esc(t.division)+'">← Back to division</button><section class="card division-application"><div class="eyebrow">PRIVATE PERSONNEL RECORD</div><h2>'+esc(t.name)+' · '+esc(t.title)+'</h2><p>'+esc(S.user.display_name||S.user.fivem)+' / '+esc(S.user.rank)+' / '+esc(S.user.callsign)+'</p><form data-endpoint="division-form-submit"><input type="hidden" name="division" value="'+esc(t.division)+'"><input type="hidden" name="form_kind" value="'+esc(t.kind)+'"><h3>01 · Form details</h3>'+t.fields.map(([k,l,typ])=>'<label for="df-'+esc(k)+'">'+esc(l)+'</label>'+(typ==='area'?'<textarea id="df-'+esc(k)+'" name="'+esc(k)+'" required maxlength="3000" rows="4"></textarea>':'<input id="df-'+esc(k)+'" name="'+esc(k)+'" type="'+(typ==='date'?'date':'text')+'" required maxlength="300">')).join('')+'<h3>02 · Account declaration</h3><label class="division-certify"><input type="checkbox" name="certify" value="yes" required> I confirm this submission is accurate. Command approval is separate.</label><div class="formerror" role="alert"></div><button type="submit" class="primary">Submit private form</button></form></section>';
}
function divisionFormQueue(command=false){
 const a=S?.division_forms;if(!a||command&&!a.command)return empty('Access restricted.');
 const records=command?a.review_queue:a.records;
 return '<section class="card"><h3>'+(command?'All submitted division forms':'My submitted forms')+'</h3><p>'+(command?'Captain+ private review queue':'Only your own submissions appear here.')+'</p>'+(!command?'<button type="button" data-division-back>← Back to Division List</button>':'')+'</section><div class="division-tiles">'+((records||[]).map(r=>'<article class="card"><div class="eyebrow">DF-'+esc(r.id)+'</div><h3>'+esc(r.division)+' · '+esc(r.kind)+'</h3><p>'+esc(r.applicant)+' · '+esc(r.rank)+'</p><p>'+esc(r.status)+'</p><button type="button" data-form-record="'+esc(r.id)+'">View form</button></article>').join('')||'<p>No submitted forms.</p>')+'</div>';
}
function divisionFormReviewView(){
 if(!S?.division_forms?.command)return empty('Captain+ access required.');
 return heading('Form Review','All submitted divisional forms')+'<div id="form-review-workspace">'+divisionFormQueue(true)+'</div>';
}
function divisionFormRecord(id,command){
 const a=S?.division_forms,r=(command&&a?.command?a.review_queue:a?.records)?.find(x=>String(x.id)===String(id));if(!r)return empty('Form unavailable.');
 const t=a.templates.find(x=>x.division===r.division&&x.kind===r.kind);
 const labels=Object.fromEntries((t?.fields||[]).map(x=>[x[0],x[1]]));
 const can=command&&a.command&&r.status==='Pending Review'&&Number(r.user_id)!==Number(S.user.id);
 return '<button type="button" data-form-mine>← Back to forms</button><section class="card division-application"><h2>DF-'+esc(r.id)+' · '+esc(t?.title||r.kind)+'</h2><p>'+esc(r.applicant)+' / '+esc(r.rank)+' / '+esc(r.callsign)+'</p><h3>'+esc(r.status)+'</h3>'+Object.entries(r.answers||{}).filter(([k])=>k!=='certify').map(([k,v])=>'<h4>'+esc(labels[k]||k)+'</h4><p class="pre">'+esc(v)+'</p>').join('')+(r.review_note?'<h3>Command decision</h3><p>'+esc(r.reviewer)+'</p><p class="pre">'+esc(r.review_note)+'</p>':'')+(can?'<form data-endpoint="division-form-review" data-id="'+esc(r.id)+'"><label>Decision<select name="decision" required><option value="">Select</option><option>Approved</option><option>Denied</option></select></label><label>Review notes<textarea name="review_note" required minlength="3" maxlength="3000"></textarea></label><div class="formerror" role="alert"></div><button class="primary" type="submit">Record decision</button></form>':'')+'</section>';
}
document.addEventListener('click',e=>{
 const b=e.target.closest('[data-application-review],[data-application-review-back],[data-form-open],[data-form-mine],[data-form-record]');if(!b)return;
 const aw=document.getElementById('application-review-workspace'),fw=document.getElementById('form-review-workspace'),dw=document.getElementById('division-workspace');
 if(aw){e.preventDefault();aw.innerHTML=b.hasAttribute('data-application-review-back')?divisionApplicationQueue():divisionApplicationRecord(b.dataset.applicationReview,true);}
 else if(fw||dw){const w=fw||dw;e.preventDefault();w.innerHTML=b.hasAttribute('data-form-open')?divisionFormEntry(b.dataset.formOpen):b.hasAttribute('data-form-record')?divisionFormRecord(b.dataset.formRecord,!!fw):divisionFormQueue(!!fw);}
});

document.addEventListener('click',e=>{if(e.target.closest('[data-recruitment-finish]'))location.reload();});
