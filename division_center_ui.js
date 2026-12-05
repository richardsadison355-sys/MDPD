function divisionCatalog(){
 const unlocked=S?.division_list?.divisions||[], templates=S?.division_applications?.templates||[];
 return [...new Map([...templates,...unlocked].map(x=>[x.id,x])).values()];
}
function divisionCenterView(){
 const d=S?.division_list;
 const cards=divisionCatalog().map(x=>{
  const unlocked=(d?.divisions||[]).some(y=>y.id===x.id);
  const record=(S?.division_applications?.records||[]).find(r=>r.division===x.id);
  return '<button type="button" class="division-tile" data-division-open="'+esc(x.id)+'"><span>'+esc(unlocked?'AUTHORIZED DIVISION':record?.status||'APPLICATION REQUIRED')+'</span><strong>'+esc(x.name)+'</strong><small>'+(unlocked?'Open SOPs, command and forms →':'Open application →')+'</small></button>';
 }).join('');
 return heading('Division List','Select a division to apply or view approved resources')+'<div id="division-workspace"><section class="card"><h3>'+(d?.command?'Command clearance':'Divisional recruitment')+'</h3><p>'+(d?.command?'Captain+ full clearance':'Apply directly inside a division. Command approval unlocks its resources.')+'</p></section><div class="division-tiles">'+(cards||'<p>No divisions available for this account.</p>')+'</div></div>';
}
function divisionDetailView(id){
 const x=(S?.division_list?.divisions||[]).find(v=>v.id===id);
 if(!x){
  const t=S?.division_applications?.templates?.find(v=>v.id===id);
  if(!t)return '<p>Division access restricted.</p>';
  const records=(S.division_applications.records||[]).filter(r=>r.division===id);
  const pending=records.some(r=>r.status==='Pending Review'),approved=records.some(r=>r.status==='Approved');
  return '<button type="button" data-division-back>← Back to Division List</button><section class="card"><h2>'+esc(t.name)+'</h2><p>Division resources are locked until your application is approved.</p>'+(!pending&&!approved?'<button type="button" class="primary" data-division-apply="'+esc(id)+'">Apply to this division</button>':pending?'<p>Application pending command review.</p>':'<p>Application approved. If access is unavailable, refresh or contact Command Staff.</p>')+records.map(r=>'<p>DA-'+esc(r.id)+' · '+esc(r.status)+' <button type="button" data-division-record="'+esc(r.id)+'">View my application</button></p>').join('')+'</section>';
 }
 const docs=(x.forms||[]).filter(f=>['division-sop','rank-structure'].includes(f.id)).map(f=>'<article class="card"><strong>'+esc(f.title)+'</strong><p><a href="/api/division-pdf/'+esc(x.id)+'/'+esc(f.id)+'.pdf" target="_blank" rel="noopener">Open PDF</a></p></article>').join('');
 return '<button type="button" data-division-back>← Back to Division List</button>' +'<section class="card"><h2>'+esc(x.name)+'</h2><p>Standard operating procedures · Draft for Command approval</p>'+ (x.sop_sections||[]).map(([a,b])=>'<h3>'+esc(a)+'</h3><p>'+esc(b)+'</p>').join('')+'</section><section class="card"><h3>Rank structure & command</h3><p>Captain+ oversight · Division Commander · Assistant Division Commander · Division Supervisor · Certified Member · Trainee</p><p>Proposed positions; appointments not verified.</p></section><div class="division-tiles">'+docs+'</div>'+divisionFormTiles(id);
}
document.addEventListener('click',e=>{const b=e.target.closest('[data-division-open],[data-division-back]');const w=document.getElementById('division-workspace');if(!b||!w)return;e.preventDefault();if(b.hasAttribute('data-division-back')){const temp=document.createElement('div');temp.innerHTML=divisionCenterView();w.replaceWith(temp.querySelector('#division-workspace'));}else w.innerHTML=divisionDetailView(b.dataset.divisionOpen);});

function divisionApplicationForm(key){
 const a=S?.division_applications,t=a?.templates?.find(x=>x.id===key);if(!t)return empty('Application unavailable.');
 const previous=(a.records||[]).filter(r=>r.division===key);
 const preview=!!(a.command||(S?.division_list?.divisions||[]).some(x=>x.id===key)||previous.some(r=>['Pending Review','Approved'].includes(r.status)));
 const records=previous.map(r=>'<button type="button" data-division-record="'+esc(r.id)+'">DA-'+esc(r.id)+' · '+esc(r.status)+'</button>').join(' ');
 const question=(q,i)=>'<fieldset class="division-question"><legend>'+esc(i)+'. '+esc(q[1])+'</legend>'+q[2].map((v,j)=>'<label><input type="radio" name="q_'+esc(q[0])+'" value="'+j+'" required> '+esc(v)+'</label>').join('')+'</fieldset>';
 const written=(ids)=>t.written.filter(x=>ids.includes(x[0])).map(([id,label])=>'<label for="application-'+esc(id)+'">'+esc(label)+'</label><textarea id="application-'+esc(id)+'" name="'+esc(id)+'" required minlength="10" maxlength="3000" rows="4"></textarea>').join('');
 return '<button type="button" data-division-open="'+esc(key)+'">← Back to division</button><section class="card division-application recruitment-form"><header class="recruitment-banner"><div class="recruitment-brand">'+brand()+'</div><div class="eyebrow">OFFICE OF COMMAND STAFF · DIVISIONAL RECRUITMENT</div><h2>'+esc(t.name)+' Application</h2><p>Atlantic Coast Roleplay · Private personnel application</p></header><div class="recruitment-metrics"><div><strong>05</strong><small>Categories</small></div><div><strong>16</strong><small>Questions</small></div><div><strong>80%</strong><small>Required knowledge score</small></div></div><p class="recruitment-notice">'+(preview?'Read-only application preview. Existing submissions remain private.':'Complete all five categories. Your test is graded when submitted.')+'</p>'+records+'<form '+(preview?'':'data-endpoint="division-application-submit"')+'><fieldset class="recruitment-fields" '+(preview?'disabled':'')+'><input type="hidden" name="division" value="'+esc(key)+'"><h3>01 · Applicant information</h3><div class="formgrid"><div><label>Applicant</label><p>'+esc(S.user.display_name||S.user.fivem)+'</p></div><div><label>Verified rank / callsign</label><p>'+esc(S.user.rank)+' / '+esc(S.user.callsign)+'</p></div></div><h3>02 · Experience & availability</h3>'+written(['motivation','experience','availability'])+'<h3>03 · Professional judgment</h3>'+written(['professionalism','scenario','development'])+'<h3>04 · Department knowledge test</h3>'+t.common.map((q,i)=>question(q,i+1)).join('')+'<h3>05 · Division knowledge test</h3>'+t.specific.map((q,i)=>question(q,i+6)).join('')+'<label class="division-certify"><input type="checkbox" name="certify" value="yes" required> I certify that this application is accurate and I understand that command approval and training are required.</label><div class="formerror" role="alert"></div></fieldset>'+(preview?'<p class="recruitment-notice">Preview only · No application will be submitted.</p>':'<button class="primary recruitment-submit" type="submit">Submit private application</button>')+'</form></section>';
}
function divisionApplicationRecord(id,reviewMode=false){
 const a=S?.division_applications,r=(reviewMode&&a?.command?a.review_queue:a?.records)?.find(x=>String(x.id)===String(id));if(!r)return empty('Application unavailable.');
 const t=a.templates.find(x=>x.id===r.division);
 const text=t.written.map(([k,l])=>'<h4>'+esc(l)+'</h4><p class="pre">'+esc(r.answers[k]||'')+'</p>').join('');
 const tests=[...t.common,...t.specific].map(([k,l,opts])=>'<h4>'+esc(l)+'</h4><p>'+esc(opts[r.answers['q_'+k]]||'Not answered')+'</p>').join('');
 const can=reviewMode&&a.command&&r.status==='Pending Review'&&Number(r.user_id)!==Number(S.user.id);
 return '<button type="button" '+(reviewMode?'data-application-review-back':'data-division-open="'+esc(r.division)+'"')+'>← Back to applications</button><section class="card division-application"><h2>DA-'+esc(r.id)+' · '+esc(t.name)+'</h2><p>'+esc(r.applicant)+' / '+esc(r.rank)+' / '+esc(r.callsign)+'</p><h3>'+esc(r.status)+' · '+esc(r.score*10)+'%</h3>'+text+'<h3>Knowledge assessment answers</h3>'+tests+(r.review_note?'<h3>Command decision</h3><p>'+esc(r.reviewer)+'</p><p class="pre">'+esc(r.review_note)+'</p>':'')+(can?'<form data-endpoint="division-application-review" data-id="'+esc(r.id)+'"><h3>Command review</h3><label>Decision<select name="decision" required><option value="">Select</option>'+(r.score>=8?'<option>Approved</option>':'')+'<option>Denied</option></select></label><label>Review notes<textarea name="review_note" required minlength="3" maxlength="3000"></textarea></label><div class="formerror"></div><button class="primary" type="submit">Record decision</button></form>':'')+'</section>';
}
document.addEventListener('click',e=>{const b=e.target.closest('[data-division-apply],[data-division-record]');const w=document.getElementById('division-workspace');if(!b||!w)return;e.preventDefault();w.innerHTML=b.hasAttribute('data-division-apply')?divisionApplicationForm(b.dataset.divisionApply):divisionApplicationRecord(b.dataset.divisionRecord);});

function divisionApplicationReviewView(){
 const a=S?.division_applications;if(!a?.command)return empty('Captain+ access required.');
 return heading('Divisional Application Review','Private command recruitment queue')+'<div id="application-review-workspace">'+divisionApplicationQueue()+'</div>';
}
function divisionApplicationQueue(){
 const a=S?.division_applications;if(!a?.command)return empty('Captain+ access required.');
 return '<section class="card"><h3>All submitted applications</h3><p>Only Captain+ can view this queue.</p></section><div class="division-tiles">'+((a.review_queue||[]).map(r=>'<article class="card"><div class="eyebrow">DA-'+esc(r.id)+'</div><h3>'+esc(a.templates.find(t=>t.id===r.division)?.name||r.division)+'</h3><p>'+esc(r.applicant)+' · '+esc(r.rank)+'</p><p>'+esc(r.status)+' · '+esc(r.score*10)+'%</p><button type="button" data-application-review="'+esc(r.id)+'">Review application</button></article>').join('')||'<p>No submitted applications.</p>')+'</div>';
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
