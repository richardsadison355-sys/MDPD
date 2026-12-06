function mdpdAuditPurgePanel(){
 const a=S?.audit_purge;if(!a?.allowed)return '';
 const history=(a.history||[]).map(r=>'<details class="record"><summary><strong>PURGE-'+esc(r.id)+' · '+esc(r.deleted_count)+' entries removed</strong> · '+esc(r.created)+'</summary><p>'+esc(r.actor)+' / '+esc(r.rank)+'</p><p class="pre">'+esc(r.reason)+'</p></details>').join('');
 return '<section class="card"><h3>Audit log maintenance</h3><p><strong>'+esc(a.count)+'</strong> existing audit entries</p><p class="muted">Police Commander+ only. Purging removes the existing portal audit entries permanently, but keeps a separate command purge receipt. Personnel records, reports and other review histories are not affected.</p><button class="danger" type="button" data-action="audit-purge-open">Purge Audit Logs</button></section><section class="card"><h3>Command purge history</h3>'+(history||'<p class="muted">No purge operations recorded.</p>')+'</section>';
}
