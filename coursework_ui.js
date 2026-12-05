const courseKinds=['Text entry','File upload','Website link','Google Docs link','Quiz'];
function courseDate(d){const x=new Date(d);return Number.isNaN(x.getTime())?esc(d):esc(x.toLocaleString());}
function courseItem(id){return S.coursework?.items?.find(x=>String(x.id)===String(id))}
function courseMine(id){return S.coursework?.mine?.find(x=>String(x.item_id)===String(id))}
function courseStatus(item){const r=courseMine(item.id);if(r)return r.score===null?'Submitted · awaiting grade':'Graded · '+r.score+'/'+item.points;return (S.coursework.attempts||[]).includes(item.id)?'In progress':new Date(item.due)<new Date()?'Overdue':'Not submitted'}
function courseHeader(title,subtitle){return '<header class="recruitment-banner"><div class="recruitment-brand">'+brand()+'</div><div class="eyebrow">OFFICE OF COMMAND STAFF · DEPARTMENTAL TRAINING</div><h2>'+esc(title)+'</h2><p>'+esc(subtitle)+'</p></header>'}
function courseDashboard(){
 const a=S?.coursework;if(!a?.eligible)return empty('Coursework unavailable.');
 const due=a.items.filter(x=>!courseMine(x.id)).slice().sort((x,y)=>x.due.localeCompare(y.due));
 const modules=a.modules.map(m=>'<details class="card course-module" open><summary><strong>'+esc(m.title)+'</strong><small>'+a.items.filter(i=>i.module_id===m.id).length+' assignments</small></summary><p class="pre">'+esc(m.description)+'</p>'+a.items.filter(i=>i.module_id===m.id).map(i=>'<button type="button" class="course-item" data-course-open="'+esc(i.id)+'"><span><strong>'+esc(i.title)+'</strong><small>'+esc(i.kind)+' · Due '+courseDate(i.due)+' · '+esc(i.points)+' pts</small></span><span class="course-status">'+esc(courseStatus(i))+'</span></button>').join('')+'</details>').join('');
 return '<section class="card recruitment-form">'+courseHeader('Departmental Class Assignments','Modules · coursework · examinations')+'<div class="recruitment-metrics"><div><strong>'+a.modules.length+'</strong><small>Modules</small></div><div><strong>'+due.length+'</strong><small>Outstanding</small></div><div><strong>'+a.mine.length+'</strong><small>Submitted</small></div></div></section>'+(a.command?'<section class="card"><div class="recruitment-actions"><button data-course-view="module" type="button">Create module</button><button data-course-view="create" type="button" class="primary">Publish assignment / quiz</button><button data-course-view="review" type="button">Review & grade</button></div></section>':'')+'<section class="card"><h3>Upcoming & overdue</h3>'+ (due.map(i=>'<p><button type="button" data-course-open="'+esc(i.id)+'">'+esc(i.title)+'</button> · '+courseDate(i.due)+' · '+esc(courseStatus(i))+'</p>').join('')||'<p>No outstanding assignments.</p>')+'</section>'+(modules||'<section class="card"><p>No modules have been published.</p></section>');
}
function courseworkView(){return heading('Departmental Class Assignments','Departmental learning management')+'<div id="course-workspace">'+courseDashboard()+'</div>'}
function courseBack(){return '<button type="button" data-course-view="home">← Back to modules</button>'}
function courseField(k,l,t='text',v=''){return '<label>'+esc(l)+'<input name="'+esc(k)+'" type="'+t+'" required value="'+esc(v)+'"></label>'}
function courseArea(k,l){return '<label>'+esc(l)+'<textarea name="'+esc(k)+'" required rows="4"></textarea></label>'}
function courseForm(action,content,button){return '<form data-course-action="'+action+'">'+content+'<div class="formerror" role="alert"></div><button type="submit" class="primary recruitment-submit">'+esc(button)+'</button></form>'}
function courseQuestionEditor(){return '<fieldset class="course-question-editor"><legend>Quiz question</legend>'+courseArea('prompt','Question')+Array.from({length:4},(_,i)=>courseField('opt'+i,'Option '+String.fromCharCode(65+i))).join('')+'<label>Correct answer<select name="correct" required><option value="">Select</option>'+Array.from({length:4},(_,i)=>'<option value="'+i+'">'+String.fromCharCode(65+i)+'</option>').join('')+'</select></label><button type="button" data-course-remove-question>Remove question</button></fieldset>'}
function courseCreateView(mode){
 const a=S.coursework;if(!a.command)return empty('Captain+ only.');
 if(mode==='module')return courseBack()+'<section class="card division-application recruitment-form">'+courseHeader('New module','Publish a departmental learning module')+courseForm('module-create',courseField('title','Module name')+courseArea('description','Module overview'),'Publish module')+'</section>';
 if(!a.modules.length)return courseBack()+'<section class="card"><p>Create a module first.</p><button data-course-view="module" type="button">Create module</button></section>';
 return courseBack()+'<section class="card division-application recruitment-form">'+courseHeader('New assignment','Publish coursework or a forward-only quiz')+courseForm('item-create','<label>Module<select name="module_id" required>'+a.modules.map(m=>'<option value="'+esc(m.id)+'">'+esc(m.title)+'</option>').join('')+'</select></label>'+courseField('title','Assignment title')+courseArea('instructions','Instructions / study material / resource links')+'<label>Submission type<select name="kind">'+courseKinds.map(k=>'<option>'+esc(k)+'</option>').join('')+'</select></label>'+courseField('due','Due date and time (your local time)','datetime-local')+'<label>Points<input name="points" type="number" required min="1" max="1000" value="100"></label><section data-course-questions hidden><h3>Quiz questions</h3><p>Set four options and one correct answer per question. Learners see one question at a time.</p><div data-course-question-list></div><button type="button" data-course-add-question>Add question</button></section>','Publish assignment')+'</section>';
}
function courseSubmission(r,i,review=false){
 let body='';
 if(i.kind==='File upload')body='<button type="button" data-course-download="'+esc(r.id)+'">Download '+esc(r.filename)+'</button>';
 else if(i.kind==='Google Docs link'||i.kind==='Website link')body='<p><a href="'+esc(r.content)+'" target="_blank" rel="noopener noreferrer">Open submitted link</a></p>';
 else if(i.kind==='Quiz'){let q={};try{q=JSON.parse(r.content)}catch{}body='<p>Correct answers: '+esc(q.correct??0)+' / '+esc(q.total??0)+'</p>'}
 else body='<p class="pre">'+esc(r.content)+'</p>';
 const grade=r.score===null?'Awaiting grade':r.score+' / '+i.points;
 return '<article class="card"><h4>'+esc(r.author_name)+' · CW-'+esc(r.id)+'</h4><p>'+esc(grade)+' · '+(r.late?'Late':'On time')+'</p>'+body+(r.feedback?'<h4>Feedback</h4><p class="pre">'+esc(r.feedback)+'</p><p>'+esc(r.reviewer)+'</p>':'')+(review&&i.kind!=='Quiz'&&Number(r.user_id)!==Number(S.user.id)?courseForm('grade','<input type="hidden" name="id" value="'+esc(r.id)+'"><label>Score / '+esc(i.points)+'<input name="score" type="number" min="0" max="'+esc(i.points)+'" required value="'+esc(r.score??'')+'"></label>'+courseArea('feedback','Grading feedback'),'Save grade'):'')+'</article>';
}
function courseOpen(id){
 const i=courseItem(id);if(!i)return empty('Assignment unavailable.');
 const r=courseMine(id);
 let content='<section class="card division-application recruitment-form">'+courseHeader(i.title,i.kind+' · '+i.points+' points')+'<div class="course-instructions"><p><strong>Due:</strong> '+courseDate(i.due)+' · '+esc(courseStatus(i))+'</p><h3>Instructions & study material</h3><p class="pre">'+esc(i.instructions)+'</p></div>';
 if(r)return courseBack()+content+courseSubmission(r,i)+'</section>';
 if(i.kind==='Quiz'){
  const resume=(S.coursework.attempts||[]).includes(i.id);
  return courseBack()+content+courseForm('quiz-start','<input type="hidden" name="item_id" value="'+esc(i.id)+'">'+(resume?'<p>Resume at the next unanswered question.</p>':'<section class="recruitment-warning"><h3>Read before starting</h3><p>There are '+esc(i.count)+' questions. Once you begin, you cannot return to earlier questions. Confirm each final answer. Progress is saved.</p></section><label class="division-certify"><input type="checkbox" name="quiz_warning" value="yes" required> I understand the forward-only quiz rules.</label>'),resume?'Resume quiz':'Start quiz')+'</section>';
 }
 let field=i.kind==='File upload'?'<label>Attach file (max 2 MB)<input name="attachment" type="file" accept=".pdf,.doc,.docx,.txt,.rtf,.png,.jpg,.jpeg,.xlsx,.csv,.pptx" required></label>':i.kind==='Text entry'?courseArea('content','Your response'):courseField('content',i.kind==='Google Docs link'?'Google Docs sharing link (grant Command Staff access)':'HTTPS website link','url');
 return courseBack()+content+courseForm('submit','<input type="hidden" name="item_id" value="'+esc(i.id)+'">'+field+'<label class="division-certify"><input type="checkbox" name="certify" value="yes" required> I confirm this is my own roleplay coursework.</label>','Submit assignment')+'</section>';
}
function courseQuizPage(r){
 const q=r.question;
 return '<section class="card recruitment-form">'+courseHeader(r.title,'Departmental examination')+'<div class="recruitment-progress"><strong>Question '+esc(r.position+1)+' of '+esc(r.total)+'</strong><progress value="'+esc(r.position)+'" max="'+esc(r.total)+'"></progress><p>Check your answer before continuing. You cannot go back.</p></div>'+courseForm('quiz-answer','<input type="hidden" name="item_id" value="'+esc(r.item_id)+'"><input type="hidden" name="position" value="'+esc(r.position)+'"><fieldset class="division-question"><legend>'+esc(q[1])+'</legend>'+q[2].map((v,j)=>'<div class="quiz-option"><label><input type="radio" name="choice" value="'+j+'" required><span>'+esc(v)+'</span></label><button type="button" data-quiz-eliminate aria-pressed="false">Cross out</button></div>').join('')+'</fieldset><label class="division-certify"><input type="checkbox" name="answer_confirm" value="yes" required> I confirm this is my final answer. I cannot return to this question.</label>',r.position+1===r.total?'Submit completed quiz':'Lock answer & continue →')+'</section>';
}
function courseReview(){
 const a=S.coursework;if(!a.command)return empty('Captain+ only.');
 return courseBack()+'<section class="card"><h2>Assignment review & grades</h2><p>Private command review queue.</p>'+(a.queue.map(r=>{const i=courseItem(r.item_id);return i?'<details><summary>'+esc(i.title)+' · '+esc(r.author_name)+' · '+(r.score===null?'Awaiting grade':'Graded')+'</summary>'+courseSubmission(r,i,true)+'</details>':''}).join('')||'<p>No submissions.</p>')+'</section>';
}
function courseShow(html){const w=document.getElementById('course-workspace');if(w)w.innerHTML=html}
async function courseRefresh(){S.coursework=await api('course-state',{});}
document.addEventListener('click',async e=>{
 const b=e.target.closest('[data-course-view],[data-course-open],[data-course-add-question],[data-course-remove-question],[data-course-download]');if(!b||!document.getElementById('course-workspace'))return;e.preventDefault();
 if(b.hasAttribute('data-course-view')){const v=b.dataset.courseView;courseShow(v==='home'?courseDashboard():v==='review'?courseReview():courseCreateView(v));}
 else if(b.hasAttribute('data-course-open'))courseShow(courseOpen(b.dataset.courseOpen));
 else if(b.hasAttribute('data-course-add-question')){const list=b.closest('form').querySelector('[data-course-question-list]');if(list.children.length<50)list.insertAdjacentHTML('beforeend',courseQuestionEditor());}
 else if(b.hasAttribute('data-course-remove-question'))b.closest('.course-question-editor').remove();
 else if(b.hasAttribute('data-course-download')){b.disabled=true;try{const r=await api('course-download',{id:b.dataset.courseDownload});const bytes=Uint8Array.from(atob(r.data),ch=>ch.charCodeAt(0));const url=URL.createObjectURL(new Blob([bytes],{type:'application/octet-stream'}));const a=document.createElement('a');a.href=url;a.download=r.filename;a.click();setTimeout(()=>URL.revokeObjectURL(url),30000);}catch(err){alert(err.message)}finally{b.disabled=false;}}
});
document.addEventListener('change',e=>{
 const f=e.target.closest?.('[data-course-action]');if(!f)return;
 if(e.target.name==='kind'){const section=f.querySelector('[data-course-questions]');if(section){section.hidden=e.target.value!=='Quiz';for(const el of section.querySelectorAll('input,textarea,select'))el.disabled=section.hidden;if(!section.hidden&&!section.querySelector('.course-question-editor'))section.querySelector('[data-course-question-list]').insertAdjacentHTML('beforeend',courseQuestionEditor());}}
 if(e.target.name==='choice'){const c=f.querySelector('[name="answer_confirm"]');if(c)c.checked=false;}
});
document.addEventListener('submit',async e=>{
 const f=e.target;if(!f.matches?.('[data-course-action]'))return;e.preventDefault();e.stopImmediatePropagation();if(f.dataset.busy)return;f.dataset.busy='1';const b=f.querySelector('button[type="submit"]'),err=f.querySelector('.formerror');if(b)b.disabled=true;
 const action=f.dataset.courseAction,d=Object.fromEntries(new FormData(f));
 try{
  if(action==='item-create'){d.due=new Date(d.due).toISOString();if(d.kind==='Quiz')d.questions=[...f.querySelectorAll('.course-question-editor')].map(q=>({prompt:q.querySelector('[name="prompt"]').value,options:[0,1,2,3].map(i=>q.querySelector('[name="opt'+i+'"]').value),correct:Number(q.querySelector('[name="correct"]').value)}));for(const k of ['prompt','opt0','opt1','opt2','opt3','correct'])delete d[k];}
  if(action==='submit'&&d.attachment){const file=d.attachment;if(!file.size||file.size>2097152)throw new Error('Choose a file under 2 MB.');const bytes=new Uint8Array(await file.arrayBuffer());let binary='';for(let i=0;i<bytes.length;i+=8192)binary+=String.fromCharCode(...bytes.subarray(i,i+8192));d.filename=file.name;d.file_data=btoa(binary);delete d.attachment;}
  const r=await api('course-'+action,d);
  if(!f.isConnected)return;
  if((action==='quiz-start'||action==='quiz-answer')&&!r.complete){if(!S.coursework.attempts.includes(r.item_id))S.coursework.attempts.push(r.item_id);courseShow(courseQuizPage(r));return;}
  await courseRefresh();
  if(!f.isConnected)return;
  if(r?.complete)courseShow('<section class="card recruitment-form">'+courseHeader('Submission received','Departmental coursework')+'<div class="recruitment-success"><h2>Thank you for completing your assignment!</h2><p>Reference: '+esc(r.number)+'</p>'+(r.score!==null&&r.score!==undefined?'<p>Score: '+esc(r.score)+' / '+esc(r.points)+'</p>':'<p>Awaiting command grading.</p>')+'<p>Respectfully, MDPD Command Staff</p>'+courseBack()+'</div></section>');
  else courseShow(action==='grade'?courseReview():courseDashboard());
 }catch(errr){if(err)err.textContent=errr.message||'Unable to complete request.';}
 finally{delete f.dataset.busy;if(b)b.disabled=false;}
},true);
