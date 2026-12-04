from pathlib import Path
def rep(s,a,b):
    if s.count(a)!=1: raise RuntimeError('Police reports: source mismatch: '+a[:90])
    return s.replace(a,b,1)
p=Path('app.py');s=p.read_text()
s=rep(s,'import os,','import os,') if False else s
s=rep(s,'from contextlib import contextmanager','from contextlib import contextmanager\nimport police_reports')
s=rep(s,'        CREATE TABLE IF NOT EXISTS discipline(','''        CREATE TABLE IF NOT EXISTS police_reports(
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          kind TEXT NOT NULL,
          author_id INTEGER NOT NULL REFERENCES users(id),
          author_name TEXT NOT NULL,
          author_rank TEXT NOT NULL,
          author_callsign TEXT NOT NULL,
          fields TEXT NOT NULL,
          created TEXT NOT NULL
        );
        CREATE INDEX IF NOT EXISTS police_reports_author ON police_reports(author_id,id);
        CREATE TABLE IF NOT EXISTS discipline(''')
s=rep(s,'        return out\n    def mutate', '''        if police_reports.allowed(u,ROLE_LEVELS):
            out['police_reports']=police_reports.list_reports(c,u,rows)
        return out
    def mutate''')
s=rep(s,"        if a=='discipline-create':",'''        if a=='police-report-create':
            return police_reports.create(c,u,d,ROLE_LEVELS,require,audit,now)
        if a=='police-report-read':
            return police_reports.read(c,u,d,ROLE_LEVELS,require,one,integer)
        if a=='discipline-create':''')
p.write_text(s)
p=Path('static/app.js');s=p.read_text()
s=rep(s,"['My Profile','My Files']]","...(policeAccess()?[['Reports']]:[]),['My Profile','My Files']]")
s=rep(s,"['DEPARTMENT','PERSONNEL SERVICES',n()>=5?'ADMINISTRATIVE':'ACCOUNT','ACCOUNT'][i]","g.includes('Reports')?'MDPD - POLICE':g.includes('My Profile')?'ACCOUNT':i===0?'DEPARTMENT':i===1?'PERSONNEL SERVICES':'ADMINISTRATIVE'")
s=rep(s,"case 'My Files':return disciplineView(true);","case 'Reports':return policeReportView();\ncase 'My Files':return disciplineView(true);")
s=rep(s,"case 'discipline-new':","case 'police-report-open':await openPoliceReport(id);return;\ncase 'discipline-new':")
s=rep(s,"r.number?'Saved case '+r.number:","r.report_number?'Report submitted: '+r.report_number:r.number?'Saved case '+r.number:")
s+='\n'+Path('police_reports_ui.js').read_text()
p.write_text(s)
p=Path('static/style.css');p.write_text(p.read_text()+'\n.police-section{margin:14px 0;padding:14px;border:1px solid var(--line);border-radius:10px}.police-section h3{margin:0 0 12px}.police-value{padding:8px 0;border-bottom:1px solid var(--line);overflow-wrap:anywhere}#police-list [hidden]{display:none!important}#police-fields{margin-top:12px}#police-list .record{margin-top:12px}\n')
p=Path('static/index.html');s=p.read_text();s=rep(s,'src="/app.js"','src="/app.js?v=police-reports-1"');p.write_text(s)
