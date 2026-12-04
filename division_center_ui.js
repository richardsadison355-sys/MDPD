function divisionCenterView(){
 const d=S.division_center||{},divisions=d.divisions||[],roles=d.roles||[];
 const status=d.verified?'Discord membership verified':'Discord membership not verified';
 return heading('Division Document Center','Office of the Command Staff · Restricted roleplay documents')+
 '<div class="card division-intro"><h3>'+esc(status)+'</h3><p class="muted">Only divisions authorized by your Discord role or command rank are listed. Reopen the portal to refresh your roles. Each PDF request is checked separately.</p>'+
 (!d.verified?'<p><a href="/api/discord/link">Link Discord account</a> · <a href="https://discord.gg/Qcabk5txbw" target="_blank" rel="noopener noreferrer">Join ACRP Discord</a></p>':'')+
 (roles.length?'<p class="division-role-list">'+roles.map(r=>'<span class="tag">'+esc(r.name)+'</span>').join(' ')+'</p>':'')+'</div>'+
 (divisions.length?divisions.map(v=>'<section class="card division-document-card"><div class="division-document-title"><div><p class="muted">RESTRICTED DIVISION</p><h3>'+esc(v.name)+'</h3></div><span class="tag">Authorized</span></div><div class="division-document-grid">'+v.forms.map(f=>{const url='/api/division-pdf/'+encodeURIComponent(v.id)+'/'+encodeURIComponent(f.id)+'.pdf';return '<article class="division-file"><span class="division-pdf-label">PDF</span><div><strong>'+esc(f.title)+'</strong><p class="muted">Fillable form · print or save</p><a href="'+url+'" target="_blank" rel="noopener">Open / print</a> · <a href="'+url+'" download>Download</a></div></article>'}).join('')+'</div></section>').join(''):'<div class="card"><h3>No division access</h3><p>Contact command staff to request a division role in Discord.</p></div>');
}
