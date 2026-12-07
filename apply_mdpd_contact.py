from pathlib import Path
import re
p=Path('app.py');s=p.read_text()
def rep(a,b):
    global s
    assert s.count(a)==1,'Contact patch mismatch: '+a[:100]
    s=s.replace(a,b,1)
rep('import mdpd_recruitment\n','import mdpd_recruitment\nimport mdpd_contact\n')
rep('        mdpd_recruitment.migrate(c)','        mdpd_recruitment.migrate(c)\n        mdpd_contact.migrate(c)')
rep('        if mdpd_recruitment.public_route(self,method,path,db): return','        if mdpd_contact.public_route(self,method,path,db): return\n        if mdpd_recruitment.public_route(self,method,path,db): return')
# Website-only support; do not start the former Discord contact worker.
rep("        out['promotion_scope']={'can_request':promotion_scope.allowed(u),'destinations':sorted(promotion_scope.DESTINATIONS)}","        out['promotion_scope']={'can_request':promotion_scope.allowed(u),'destinations':sorted(promotion_scope.DESTINATIONS)}\n        out['support_desk']=mdpd_contact.state(c,u,ROLE_LEVELS)")
rep("        if a=='audit-purge':","        if a in ('support-read','support-access','support-claim','support-reply','support-close','support-delete','support-clean'):\n            return mdpd_contact.action(c,u,d,a,ROLE_LEVELS,require,audit,now)\n        if a=='audit-purge':")
compile(s,'app.py','exec');p.write_text(s)
p=Path('static/app.js');s=p.read_text()
rep('${page==="SOP Library"?operationalSopLibrary():page==="Audit Logs"?mdpdAuditPurgePanel()+view():view()}</main>','${(page==="Help Needed"||page==="Support")?mdpdSupportView():page==="Administration"?mdpdSupportAccessPanel()+view():page==="SOP Library"?operationalSopLibrary():page==="Audit Logs"?mdpdAuditPurgePanel()+view():view()}</main>')
rep(" page=id;render();"," if(id==='Help Needed'||id==='Support'){await mdpdOpenHelp();return;}\n page=id;render();")
# The original render() resets unregistered pages to Overview.
# Explicitly recognize Help Needed only for an authorized Support account.
rep("if(!navs().flat().includes(page))page='Overview';","if(!navs().flat().includes(page)&&!(page==='Help Needed'&&S.support_desk?.allowed))page='Overview';")
p.write_text(s+'\n'+Path('support_desk_ui.js').read_text())
p=Path('static/style.css');p.write_text(p.read_text()+'\n'+Path('support_desk.css').read_text())
p=Path('static/index.html');s=p.read_text();s=re.sub(r'/app\.js\?v=[^"\x27 ]+','/app.js?v=website-help-desk-85',s);p.write_text(s)

p=Path('static/index.html');s=p.read_text();s=re.sub(r'/style\.css\?v=[^"\x27 ]+','/style.css?v=website-help-desk-85',s);p.write_text(s)
