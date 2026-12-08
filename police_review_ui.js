function policeReviewHistory(r){
 const events=r.review_history||[];
 if(!events.length)return '<p class="muted">Awaiting command review.</p>';
 return '<section class="review-history"><h3>Review history</h3>'+events.map((h,i)=>'<details '+(i===0?'open':'')+'><summary>'+esc(h.action)+' · '+esc(datefmt(h.created))+'</summary><p class="muted">'+esc(h.actor_name)+'</p>'+(h.note?'<div class="review-note"><p>'+esc(h.note)+'</p></div>':'')+Object.values(h.corrections||{}).map(f=>'<div class="review-note"><strong>'+esc(f.label)+'</strong><p>'+esc(f.note)+'</p></div>').join('')+'</details>').join('')+'</section>';
}
function policeReviewView(){
 const rs=S.police_review_queue||[], statuses=['Pending Review','Corrections Required','Approved'];
 return heading('Report Review','LT+ regular report review · Captain+ mandatory shift report signature queue.')+'<div class="grid">'+statuses.map(status=>'<div class="card stat"><div class="muted">'+status+'</div><strong>'+rs.filter(r=>r.review_status===status).length+'</strong></div>').join('')+'</div><div class="card"><h3>Department reports</h3><div class="formgrid"><div><label for="review-search">Search officer, type or report number</label><input id="review-search" placeholder="Search reports"></div><div><label for="review-filter">Review status</label><select id="review-filter"><option value="">All statuses</option>'+statuses.map(v=>'<option value="'+v+'" '+(v==='Pending Review'?'selected':'')+'>'+v+'</option>').join('')+'</select></div></div><div id="review-list" class="review-list">'+(rs.length?rs.map(r=>'<article class="record" data-review-status="'+esc(r.review_status)+'" '+(r.review_status!=='Pending Review'?'hidden':'')+'><div class="recordhead"><div><div class="eyebrow">RP-'+esc(r.id)+'</div><h3>'+esc(policeReportTemplates[r.kind]?.[0]||r.kind)+'</h3><p class="muted">'+esc(r.author_name)+' · '+esc(r.author_rank)+' · '+esc(datefmt(r.created))+'</p>'+tag(r.review_status)+'</div>'+btn('Review report','police-review-open',r.id)+'</div></article>').join(''):empty('No reports submitted yet.'))+'</div></div>';
}
function filterReviewQueue(){
 const q=($('#review-search')?.value||'').trim().toLowerCase(),st=$('#review-filter')?.value||'';
 document.querySelectorAll('#review-list [data-review-status]').forEach(el=>el.hidden=!!((st&&el.dataset.reviewStatus!==st)||!el.textContent.toLowerCase().includes(q)));
}
document.addEventListener('input',e=>{if(e.target.id==='review-search')filterReviewQueue()});
document.addEventListener('change',e=>{if(e.target.id==='review-filter')filterReviewQueue()});
async function openPoliceReview(id){
 if(!S.police_review_access)return;
 const r=await api('police-report-read',{id}), t=policeReportTemplates[r.kind];if(!t)throw new Error('Report template unavailable.');
 const can=r.review_status==='Pending Review'&&Number(r.author_id)!==Number(S.user.id)&&(r.kind!=='shift'||shiftReviewerAccess());
 const content=(r.kind==='shift'?shiftBanner():'')+t[1].map(([title,fs])=>'<section class="police-section"><h3>'+esc(title)+'</h3>'+fs.map(([key,label,type])=>'<div class="police-value"><strong>'+esc(label)+'</strong><div class="pre">'+esc(r.fields[key]||'—')+'</div>'+(can&&!['sign','sign-rank','sign-name'].includes(type)?'<div class="review-field"><label for="fix-'+esc(key)+'">Correction needed (leave blank if correct)</label><textarea id="fix-'+esc(key)+'" name="fix_'+esc(key)+'" maxlength="1000" placeholder="Describe what needs to be fixed"></textarea></div>':'')+'</div>').join('')+'</section>').join('');
 $('#modalbody').innerHTML='<div class="modalhead"><h2>'+esc(t[0])+'</h2>'+btn('Close','close')+'</div><p>RP-'+esc(r.id)+' · '+esc(r.author_name)+' / '+esc(r.author_rank)+'</p>'+tag(r.review_status)+policeReviewHistory(r)+(shiftCanEdit(r)?btn('Edit report','police-report-correct',r.id):'')+(can?'<form data-endpoint="police-report-review" data-id="'+esc(r.id)+'"><input type="hidden" name="version" value="'+esc(r.review_version)+'">'+content+'<label for="review-note">Overall review notes</label><textarea id="review-note" name="review_note" maxlength="3000" placeholder="General corrections or approval notes"></textarea><label for="review-decision">Decision</label><select id="review-decision" name="decision" required><option value="">Select decision</option><option value="approve">Approve report</option><option value="return">Return for corrections</option></select>'+(r.kind==='shift'?'<section class="shift-signatures"><h3>Captain+ official signature</h3><p>Signing supervisor: '+esc((S.user.display_name||S.user.fivem)+' / '+S.user.rank+' / '+S.user.callsign)+'</p><label class="shift-certify"><input type="checkbox" name="supervisor_certify" value="yes"> I electronically sign and approve this shift report. Required for approval, not for returning corrections.</label></section>':'')+'<div class="formerror" role="alert"></div><button type="submit" class="primary">Submit review decision</button></form>':content+shiftSignatures(r)+'<p class="muted">'+(Number(r.author_id)===Number(S.user.id)?'An independent authorized supervisor must review your own report.':'This report is not awaiting review.')+'</p>');
 if(!dialog.open)dialog.showModal();
}
async function openPoliceCorrection(id){
 const r=await api('police-report-read',{id});if(!shiftCanEdit(r))throw new Error('This report is not available for correction.');
 const t=policeReportTemplates[r.kind];if(!t)throw new Error('Report template unavailable.');
 $('#modalbody').innerHTML='<div class="modalhead"><h2>Correct RP-'+esc(r.id)+'</h2>'+btn('Close','close')+'</div>'+policeReviewHistory(r)+'<p class="muted">Update the original form and resubmit for command review. Your report number stays the same.</p><form data-endpoint="police-report-resubmit" data-id="'+esc(r.id)+'"><input type="hidden" name="version" value="'+esc(r.review_version)+'">'+policeFormFields(r.kind,r.fields)+'<label for="revision-note">Summary of changes (optional)</label><textarea id="revision-note" name="revision_note" maxlength="2000"></textarea><div class="formerror" role="alert"></div><button type="submit" class="primary">Resubmit corrected report</button></form>';
 const latest=(r.review_history||[]).find(x=>x.action==='Returned for Correction');
 for(const [key,fix] of Object.entries(latest?.corrections||{})){
  const el=$('#modalbody form').elements.namedItem(key);if(!el)continue;
  const note=document.createElement('div');note.className='review-note';note.textContent='Correction required: '+fix.note;el.after(note);el.setAttribute('aria-invalid','true');
  el.addEventListener('input',()=>el.removeAttribute('aria-invalid'),{once:true});
 }
 if(!dialog.open)dialog.showModal();
}
