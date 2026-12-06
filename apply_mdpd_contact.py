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
anchor="threading.Thread(target=mdpd_recruitment.role_worker,args=(db,),daemon=True,name='recruitment-role-worker').start();"
rep(anchor,anchor+" threading.Thread(target=mdpd_contact.worker,args=(db,ROLE_LEVELS),daemon=True,name='contact-ticket-worker').start();")
compile(s,'app.py','exec');p.write_text(s)
p=Path('static/index.html');s=p.read_text();s=re.sub(r'/app\.js\?v=[^"\x27 ]+','/app.js?v=contact-tickets-75',s);p.write_text(s)
