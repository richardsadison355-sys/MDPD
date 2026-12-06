from pathlib import Path
import ast,re
def rep(s,a,b):
    assert s.count(a)==1,'Audit maintenance source mismatch: '+a[:100]
    return s.replace(a,b,1)
p=Path('app.py');s=p.read_text()
# Use the actual audit writer's SQL to identify the correct table in the bundled app.
nodes=[n for n in ast.walk(ast.parse(s)) if isinstance(n,ast.FunctionDef) and n.name=='audit']
assert len(nodes)==1,'Expected exactly one audit writer'
tables=set()
for n in ast.walk(nodes[0]):
    if isinstance(n,ast.Constant) and isinstance(n.value,str):
        m=re.search(r'\bINSERT\s+(?:OR\s+\w+\s+)?INTO\s+["\x27]?([A-Za-z_][A-Za-z0-9_]*)',n.value,re.I)
        if m:tables.add(m.group(1))
assert len(tables)==1 and 'audit' in next(iter(tables)).lower(),'Cannot safely identify audit log table'
table=next(iter(tables))
print('Audit maintenance target table:',table,flush=True)
s=rep(s,'import mdpd_recruitment\n','import mdpd_recruitment\nimport audit_purge\nAUDIT_PURGE_TABLE='+repr(table)+'\n')
s=rep(s,'        mdpd_recruitment.migrate(c)','        mdpd_recruitment.migrate(c)\n        audit_purge.migrate(c)')
s=rep(s,"        out['mdpd_recruitment']=mdpd_recruitment.state(c,u,ROLE_LEVELS,rows)","        out['mdpd_recruitment']=mdpd_recruitment.state(c,u,ROLE_LEVELS,rows)\n        out['audit_purge']=audit_purge.state(c,u,ROLE_LEVELS,rows,AUDIT_PURGE_TABLE)")
s=rep(s,"        if a=='mdpd-recruitment-review':","        if a=='audit-purge':\n            return audit_purge.purge(c,u,d,ROLE_LEVELS,require,audit,now,AUDIT_PURGE_TABLE)\n        if a=='mdpd-recruitment-review':")
p.write_text(s)
p=Path('static/app.js');s=p.read_text()
# Existing rendering expression: prepend the maintenance panel without changing the audit view.
s=rep(s,'${page==="SOP Library"?operationalSopLibrary():view()}</main>','${page==="SOP Library"?operationalSopLibrary():page==="Audit Logs"?mdpdAuditPurgePanel()+view():view()}</main>')
s=rep(s,"case 'operational-sop-upload':","""case 'audit-purge-open':if(!S.audit_purge?.allowed)return;modal('Purge audit logs','audit-purge','<p class="notice">Permanent action: existing audit entries will be deleted. A command purge receipt will remain.</p><label>Reason for purge<textarea name="reason" required minlength="5" maxlength="1000"></textarea></label><label>Type PURGE to confirm<input name="confirmation" required pattern="PURGE" autocomplete="off"></label><label class="division-certify"><input type="checkbox" name="certify" value="yes" required> I authorize permanent deletion of the existing audit entries.</label>','','Purge audit logs','Police Commander+ only');return;
case 'operational-sop-upload':""")
p.write_text(s+'\n'+Path('audit_purge_ui.js').read_text())
p=Path('static/index.html');s=p.read_text();p.write_text(rep(s,'/app.js?v=mdpd-portal-brand-50','/app.js?v=audit-maintenance-51'))
