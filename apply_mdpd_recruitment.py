from pathlib import Path
def rep(s,a,b):
    assert s.count(a)==1,'Recruitment patch mismatch: '+a[:100]
    return s.replace(a,b,1)
p=Path('app.py');s=p.read_text()
s=rep(s,'import personnel_unit\n','import personnel_unit\nimport mdpd_recruitment\n')
s=rep(s,'        personnel_unit.migrate(c)','        personnel_unit.migrate(c)\n        mdpd_recruitment.migrate(c)')
s=rep(s,'        if website_release_notice.marker(self,method,path): return','        if website_release_notice.marker(self,method,path): return\n        if mdpd_recruitment.public_route(self,method,path,db): return')
s=rep(s,"        out['personnel_unit']=personnel_unit.state(c,u,ROLE_LEVELS,rows)","        out['personnel_unit']=personnel_unit.state(c,u,ROLE_LEVELS,rows)\n        out['mdpd_recruitment']=mdpd_recruitment.state(c,u,ROLE_LEVELS,rows)")
s=rep(s,"        if a=='personnel-ride-create':","        if a=='mdpd-recruitment-review':\n            return mdpd_recruitment.review(c,u,d,ROLE_LEVELS,require,audit,now,integer)\n        if a=='personnel-ride-create':")
s=rep(s,"threading.Thread(target=personnel_unit.worker,args=(db,),daemon=True,name='personnel-ride-notice').start();","threading.Thread(target=personnel_unit.worker,args=(db,),daemon=True,name='personnel-ride-notice').start(); threading.Thread(target=mdpd_recruitment.role_worker,args=(db,),daemon=True,name='recruitment-role-worker').start();")
p.write_text(s)
p=Path('static/app.js');s=p.read_text()
s=rep(s,'</form>${discordLogin()}','</form>${discordLogin()}<section class="mdpd-recruitment-cta"><small>NOW RECRUITING</small><h3>Start your MDPD journey</h3><p>Join Atlantic Coast RP and apply to the department.</p><a class="mdpd-apply-button" href="/api/mdpd-apply">Apply for MDPD Today →</a></section>')
s=rep(s,"['Divisional Application Review','Form Review']","['Application Review','Divisional Application Review','Form Review']")
s=rep(s,"case 'Divisional Application Review':","case 'Application Review':return mdpdApplicationReviewView();\ncase 'Divisional Application Review':")
p.write_text(s+'\n'+Path('mdpd_recruitment_ui.js').read_text())
p=Path('static/index.html');s=p.read_text();s=rep(s,'/app.js?v=operational-sop-44','/app.js?v=recruitment-roles-46')
import re
s=re.sub(r'/style\.css\?v=[^"\' ]+', '/style.css?v=recruitment-roles-46',s)
p.write_text(s)
p=Path('static/style.css');p.write_text(p.read_text()+'''
.mdpd-recruitment-cta{margin-top:20px;padding:20px;border:1px solid #d4af52;border-radius:12px;background:#103b2b;color:white}.mdpd-recruitment-cta small{color:#e5cc80;font-weight:750;letter-spacing:.1em}.mdpd-recruitment-cta h3{color:white;margin:8px 0}.mdpd-recruitment-cta p{color:#dce9df;margin:8px 0 16px}.mdpd-apply-button{display:block;text-align:center;padding:13px;background:#d4af52;color:#103324!important;border-radius:8px;font-weight:750;text-decoration:none}.recruitment-review-summary{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}.recruitment-review-summary div{display:flex;flex-direction:column;gap:6px}.recruitment-review-summary strong{font-size:28px;color:#174a35}.recruitment-review-record summary{cursor:pointer;display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap}.recruitment-answer{border-top:1px solid #d3dfd6;padding:12px 0}.recruitment-answer h4{margin:0 0 8px}.recruitment-review-record[hidden]{display:none!important}
''')
