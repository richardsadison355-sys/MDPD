function divisionCenterView(){
 const d=S?.division_list;
 if(!d)return '<section class="card"><h2>Division List</h2><p>Open the verified division directory.</p><p><a class="primary" href="/api/division-list">Open Division List</a></p></section>';
 const names=new Set(['k9','air-marine','swat','traffic','fto']);
 const divisions=(d.divisions||[]).filter(x=>names.has(x.id));
 const cards=divisions.map(x=>'<article class="card"><div class="eyebrow">AUTHORIZED DIVISION</div><h3>'+esc(x.name)+'</h3><p class="muted">SOPs, rank structure and command, and fillable PDF documents.</p><div class="actions"><a class="primary" href="/api/division-list/'+x.id+'">Open Division</a> <a href="/api/division-pdf/'+x.id+'/division-sop.pdf" target="_blank" rel="noopener">SOP PDF</a> <a href="/api/division-pdf/'+x.id+'/rank-structure.pdf" target="_blank" rel="noopener">Rank Structure PDF</a></div></article>').join('');
 return heading('Division List','View your authorized MDPD divisions.')+'<section class="card"><h3>'+(d.command?'Command clearance':'Divisional access')+'</h3><p>'+(d.command?'Captain+ has full access to all five divisions.':d.verified?'Only your assigned Discord divisions appear below.':'Discord membership could not be verified. Link your account or contact Command Staff.')+'</p></section><div class="grid">'+(cards||'<section class="card"><h3>No assigned divisions</h3><p>Contact Command Staff for the appropriate Discord role.</p></section>')+'</div>';
}
