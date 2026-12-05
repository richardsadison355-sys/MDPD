function googleConnectionPanel(){
 const g=S.coursework?.google;if(!g)return '';
 const status=new URLSearchParams(location.search).get('google_status');
 return '<section class="card"><h3>Google Drive</h3>'+(status?'<p>'+esc(status==='connected'?'Google authorization successful.':'Google connection status: '+status)+'</p>':'')+'<p>Department Drive: '+(g.owner_ready?'Connected':'Awaiting department authorization')+'</p><p>Personnel account: '+esc(g.email||'Not linked')+'</p>'+(g.configured?'<a href="/api/google/link">Connect Google account</a> · <a href="/api/google/import">Authorize Drive file selection (optional)</a>':'<p>Google OAuth is not configured.</p>')+(g.admin?'<p><a href="/api/google/owner">Authorize department Google Drive</a></p>':'')+'</section>';
}
function googleDocPanel(i){
 const g=S.coursework.google||{},doc=(g.docs||[]).find(x=>Number(x.item_id)===Number(i.id));
 let html='<section class="course-submit-panel"><h3>Google Drive submission</h3><p>Assigned divisions: '+esc(i.audience||'All personnel')+'</p>'+googleConnectionPanel();
 if(!g.owner_ready||!g.email)return html+'<p>Connect Google and wait for department authorization before creating a document.</p></section>';
 if(doc)return html+'<p><a target="_blank" rel="noopener noreferrer" href="https://docs.google.com/document/d/'+esc(doc.file_id)+'/edit">Open your individual Google document</a></p>'+courseForm('google-submit','<input type="hidden" name="item_id" value="'+esc(i.id)+'"><label class="division-certify"><input type="checkbox" name="certify" value="yes" required> I confirm this is my original work and understand my editing access will be removed.</label>','Submit and lock document')+'</section>';
 return html+'<button type="button" class="primary" data-google-create="'+esc(i.id)+'">Create Google Document</button> '+(g.import_ready?'<button type="button" data-google-list="'+esc(i.id)+'">Select from Google Drive</button>':'')+'<div id="google-file-list"></div><p>Imported work is copied into a new department-owned document. Your original file remains unchanged.</p></section>';
}
document.addEventListener('click',async e=>{
 const b=e.target.closest?.('[data-google-create],[data-google-list],[data-google-review]');if(!b)return;
 e.preventDefault();b.disabled=true;
 try{
  if(b.dataset.googleReview){const r=await api('course-google-review',{id:b.dataset.googleReview});location.href=r.url;return;}
  const id=b.dataset.googleCreate||b.dataset.googleList;
  if(b.dataset.googleList){const r=await api('course-google-list',{item_id:id});const el=document.getElementById('google-file-list');if(el)el.innerHTML=r.files.length?r.files.map(f=>'<p><button type="button" data-google-create="'+esc(id)+'" data-source="'+esc(f.id)+'">'+esc(f.name)+'</button></p>').join(''):'<p>No Google Docs found.</p>';return;}
  const r=await api('course-google-create',{item_id:id,source:b.dataset.source||''});await courseRefresh();courseShow(courseOpen(id,true));
 }catch(err){alert(err.message||'Google request failed.');}
 finally{b.disabled=false;}
});
