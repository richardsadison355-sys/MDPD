from pathlib import Path
def rep(s,a,b):
    assert s.count(a)==1,'Division patch mismatch: '+a[:100]
    return s.replace(a,b,1)
p=Path('app.py');s=p.read_text()
s=rep(s,'import discord_auth\n','import discord_auth\nimport division_center\nimport police_report_pdf\n')
s=rep(s,"                if method=='GET' and path=='/api/roster.pdf':","                if method=='GET' and path.startswith('/api/police-report-pdf/'):\n                    return police_report_pdf.serve(self,c,u,ROLE_LEVELS,path,require,one,rows,integer)\n                if method=='GET' and path in ('/api/division-center','/api/division-list'):\n                    return division_center.serve_center(self,c,u,ROLE_LEVELS,require)\n                if method=='GET' and path.startswith('/api/division-list/'):\n                    return division_center.serve_detail(self,c,u,ROLE_LEVELS,path,require)\n                if method=='GET' and path.startswith('/api/division-pdf/'):\n                    return division_center.serve(self,c,u,ROLE_LEVELS,path,require)\n                if method=='GET' and path=='/api/roster.pdf':")
s=rep(s,"        out['fto']=fto.state(c,u,ROLE_LEVELS,rows)","        out['division_list']=division_center.state(c,u,ROLE_LEVELS)\n        out['fto']=fto.state(c,u,ROLE_LEVELS,rows)")
p.write_text(s)
p=Path('static/app.js');s=p.read_text()
s=rep(s,"case 'Radio SOP':","case 'Division List':return divisionCenterView();\ncase 'Radio SOP':")
# Replace existing division view when present, otherwise provide a new menu entry.
for name in ('Divisions','Division','Division Management','Divisional Access Levels','Division Document Center'):
    anchor="case '"+name+"':"
    if s.count(anchor)==1:s=s.replace(anchor,anchor+"return divisionCenterView();",1)
s=rep(s," const buttons=[...side.querySelectorAll('.navbtn[data-action=\"nav\"][data-id]')];"," const aliases=['Division List','Divisions','Division','Division Management','Divisional Access Levels','Division Document Center'];const matches=[...side.querySelectorAll('.navbtn[data-action=\"nav\"][data-id]')].filter(b=>aliases.includes(b.dataset.id));let b=matches.shift();if(!b){b=document.createElement('button');b.type='button';b.className='navbtn';side.append(b);}b.dataset.action='nav';b.dataset.id='Division List';b.textContent='Division List';for(const duplicate of matches)duplicate.remove();\n const buttons=[...side.querySelectorAll('.navbtn[data-action=\"nav\"][data-id]')];")
p.write_text(s+'\n'+Path('division_center_ui.js').read_text())
p=Path('static/index.html');s=p.read_text()
s=rep(s,'/app.js?v=discord-login-fix-17','/app.js?v=cad-records-26')
p.write_text(s)

# Queue a private notice in the same transaction as a newly issued strike.
p=Path('app.py');s=p.read_text()
s=rep(s,'import division_center\n','import division_center\nimport division_strike_notice\n')
s=rep(s,"            c.execute('INSERT INTO discipline(user_id,issuer_id,kind,reason,policy,corrective,issued,expires) VALUES(?,?,?,?,?,?,?,?)',(t['id'],u['id'],kind,reason,policy,corrective,issued,issued+DISCIPLINE_RETENTION))","            record=c.execute('INSERT INTO discipline(user_id,issuer_id,kind,reason,policy,corrective,issued,expires) VALUES(?,?,?,?,?,?,?,?)',(t['id'],u['id'],kind,reason,policy,corrective,issued,issued+DISCIPLINE_RETENTION))\n            if kind=='Strike':division_strike_notice.enqueue(c,record.lastrowid,t['id'])")
s=rep(s,"threading.Thread(target=discipline_sweeper,daemon=True,name='discipline-retention').start();","threading.Thread(target=discipline_sweeper,daemon=True,name='discipline-retention').start(); threading.Thread(target=division_strike_notice.worker,args=(db,),daemon=True,name='division-strike-notice').start();")
p.write_text(s)

p=Path('static/style.css');p.write_text(p.read_text()+'''
.record-sheet{background:white;color:#20242a;border:1px solid #b7bbc1;padding:18px;margin:14px 0;font-family:Arial,sans-serif}.record-sheet-title{font-weight:800;font-size:20px;margin-bottom:12px}.record-sheet-meta{border-bottom:1px solid #b7bbc1;padding:8px 0}.record-sheet .police-section{border:0;border-radius:0;padding:0;margin:12px 0;background:white;color:#20242a;box-shadow:none}.record-sheet .police-section h3{background:#e5e7eb;color:#20242a;text-transform:uppercase;font-size:13px;padding:6px 9px;border-block:1px solid #b7bbc1;margin:0}.record-sheet-grid,.record-sheet .formgrid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:0}.record-sheet .police-value,.record-sheet .formgrid>div{padding:8px;border:1px solid #b7bbc1;margin:0;min-width:0}.record-sheet .police-value strong,.record-sheet label{font-size:11px;font-weight:500;color:#454951;display:block}.record-sheet .pre{white-space:pre-wrap;overflow-wrap:anywhere}.record-sheet .record-wide,.record-sheet .formgrid>div:has(textarea){grid-column:1/-1}.record-sheet input,.record-sheet textarea,.record-sheet select{background:white;color:#20242a;border:0;border-radius:0;box-shadow:none;width:100%;padding:6px 0}.record-sheet input:focus,.record-sheet textarea:focus,.record-sheet select:focus{outline:2px solid #52745e}.record-sheet textarea{min-height:100px}@media(max-width:650px){.record-sheet-grid,.record-sheet .formgrid{grid-template-columns:1fr}.record-sheet{padding:8px}}
''')

# Always include the directory in the original sidebar, before enhancement.
p=Path('static/app.js');s=p.read_text()
anchor="...(policeAccess()?[['Reports']]:[])"
s=rep(s,anchor,"...(policeAccess()?[['Reports']]:[]),['Division List']")
p.write_text(s)

p=Path('static/style.css');p.write_text(p.read_text()+'''
#police-report-form .record-sheet{background:#e2e8ee;padding:10px;border:1px solid #aebbc8}#police-report-form .police-section{background:#eaf0f5;border:1px solid #b9c5d0;margin:8px 0}#police-report-form .police-section h3{background:linear-gradient(#fff,#c4d0dc);font-weight:500;color:#435568;padding:9px 12px}#police-report-form .formgrid{gap:10px;padding:12px;grid-template-columns:repeat(auto-fit,minmax(170px,1fr))}#police-report-form .formgrid>div{border:0;padding:0}#police-report-form input,#police-report-form select,#police-report-form textarea{border:1px solid #aebbc8;background:#f8fafc;padding:7px;border-radius:0}#police-report-form textarea{min-height:160px;background:white}#police-report-form label{font-size:13px;color:#526273}#police-report-form .formgrid>div:has(textarea){grid-column:1/-1}
''')
