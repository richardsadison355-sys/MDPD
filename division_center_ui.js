function divisionCenterView(){
 const d=S?.division_list;
 const divisions=(d?.divisions||[]).filter(x=>['k9','air-marine','swat','traffic','fto'].includes(x.id));
 const cards=divisions.map(x=>'<button type="button" class="division-tile" data-division-open="'+esc(x.id)+'"><span>AUTHORIZED DIVISION</span><strong>'+esc(x.name)+'</strong><small>Open SOPs, command and documents →</small></button>').join('');
 return heading('Division List','Authorized division directory')+'<div id="division-workspace"><section class="card"><h3>'+(d?.command?'Command clearance':'Divisional access')+'</h3><p>'+(d?.command?'Captain+ full clearance':d?.verified?'Your assigned Discord divisions':'Division membership unavailable. Contact Command Staff.')+'</p></section><div class="division-tiles">'+(cards||'<p>No authorized divisions available.</p>')+'</div></div>';
}
function divisionDetailView(id){
 const x=(S?.division_list?.divisions||[]).find(v=>v.id===id);
 if(!x)return '<p>Division access restricted.</p>';
 const docs=(x.forms||[]).map(f=>'<article class="card"><strong>'+esc(f.title)+'</strong><p><a href="/api/division-pdf/'+esc(x.id)+'/'+esc(f.id)+'.pdf" target="_blank" rel="noopener">Open PDF</a></p></article>').join('');
 return '<button type="button" data-division-back>← Back to Division List</button><section class="card"><h2>'+esc(x.name)+'</h2><p>Standard operating procedures · Draft for Command approval</p>'+ (x.sop_sections||[]).map(([a,b])=>'<h3>'+esc(a)+'</h3><p>'+esc(b)+'</p>').join('')+'</section><section class="card"><h3>Rank structure & command</h3><p>Captain+ oversight · Division Commander · Assistant Division Commander · Division Supervisor · Certified Member · Trainee</p><p>Proposed positions; appointments not verified.</p></section><div class="division-tiles">'+docs+'</div>';
}
document.addEventListener('click',e=>{const b=e.target.closest('[data-division-open],[data-division-back]');const w=document.getElementById('division-workspace');if(!b||!w)return;e.preventDefault();if(b.hasAttribute('data-division-back')){const temp=document.createElement('div');temp.innerHTML=divisionCenterView();w.replaceWith(temp.querySelector('#division-workspace'));}else w.innerHTML=divisionDetailView(b.dataset.divisionOpen);});
