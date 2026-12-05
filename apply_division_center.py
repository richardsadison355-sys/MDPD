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
s=rep(s,'/app.js?v=discord-login-fix-17','/app.js?v=department-coursework-39')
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
anchor="...(policeAccess()?[['Reports','Radio SOP']]:[])"
s=rep(s,anchor,"...(policeAccess()?[['Reports','Radio SOP']]:[]),['Division List']")
p.write_text(s)

p=Path('static/style.css');p.write_text(p.read_text()+'''
#police-report-form .record-sheet{background:#e2e8ee;padding:10px;border:1px solid #aebbc8}#police-report-form .police-section{background:#eaf0f5;border:1px solid #b9c5d0;margin:8px 0}#police-report-form .police-section h3{background:linear-gradient(#fff,#c4d0dc);font-weight:500;color:#435568;padding:9px 12px}#police-report-form .formgrid{gap:10px;padding:12px;grid-template-columns:repeat(auto-fit,minmax(170px,1fr))}#police-report-form .formgrid>div{border:0;padding:0}#police-report-form input,#police-report-form select,#police-report-form textarea{border:1px solid #aebbc8;background:#f8fafc;padding:7px;border-radius:0}#police-report-form textarea{min-height:160px;background:white}#police-report-form label{font-size:13px;color:#526273}#police-report-form .formgrid>div:has(textarea){grid-column:1/-1}
''')

p=Path('static/app.js');s=p.read_text()
s=rep(s,"case 'Division List':return divisionCenterView();","case 'Quick Links':return quickLinksView();\ncase 'Division List':return divisionCenterView();")
s=rep(s,"... (policeAccess()?", "... (policeAccess()?") if False else s
s=rep(s,"...(policeAccess()?[['Reports','Radio SOP']]:[]),['Division List']","...(policeAccess()?[['Reports','Radio SOP','Quick Links']]:[]),['Division List']")
p.write_text(s+'\n'+"const quickGroups={\"Operations\":[\"Map|Postal,Location,Notes\",\"Display Call|CAD incident number,Call details\",\"TRS|Unit,Traffic stop location,Reason\",\"FG|Location,Grid reference\",\"Plate|Plate,State\",\"Person|First name,Last name,Date of birth\",\"Queries|Query type,Search value\",\"Msgs|Recipient,Message\",\"Reporting|Report type,CAD reference\",\"Call Queue|Incident number,Priority,Location\",\"Time Stamp|Incident number,Event,Time\",\"Unit Times|Unit,Start time,End time\"],\"Status\":[\"E|Unit,Incident number,Notes\",\"S|Unit,Incident number,Notes\",\"OK|Unit,Incident number,Notes\",\"UT/2nd Loc|Unit,Incident number,Notes\",\"AD/2nd Loc|Unit,Incident number,Notes\",\"C|Unit,Incident number,Notes\",\"OOS|Unit,Incident number,Notes\",\"Clear w/Dispo|Unit,Incident number,Notes\",\"More|Unit,Incident number,Notes\",\"Units|Unit,Incident number,Notes\",\"Blackout Screen|Unit,Incident number,Notes\",\"Panic|Unit,Incident number,Notes\"],\"Links\":[\"Body Cam|Recording reference,Incident number,Notes\"],\"Miscellaneous\":[\"Find Address|Street,City,Postal\",\"Modify Login|Unit,Jurisdiction\",\"Dark Mode\",\"Reset Columns\",\"Out of Vehicle|Unit,Location\",\"Logout\"],\"Personnel / Unit\":[\"Vehicle Search|Plate,State,VIN\",\"Person Search|Name,Date of birth\",\"Unit Status|Unit,Status\",\"Activity Log Entry|Date,Time,Activity,Notes\",\"Ride Along|Officer,Guest,Start time\"],\"Incident\":[\"Primary Unit|Incident number,Unit\",\"Generate Case #|Incident number,Case reference\",\"Incident Search|Incident number,Date\",\"Change Address|Incident number,New address\",\"Change Problem|Incident number,New incident type\"],\"Query\":[\"Boat Check|Registration,State\",\"GUN|Serial number,Description\"],\"Reference\":[\"Penal Code|Code,Offense\",\"Road Conditions|Location,Condition\"],\"Look\":[\"PulseSquare (default)\",\"PulseEnterprise\",\"PulseField\",\"PulseMin\"]};\nfunction quickLinksView(){return heading('Quick Links','MDPD roleplay operations shortcuts')+'<div id=\"quick-panel\">'+Object.entries(quickGroups).map(([g,items])=>'<section class=\"card quick-group\"><h3>'+esc(g)+'</h3><div class=\"quick-grid\">'+items.map(x=>'<button type=\"button\" data-quick=\"'+esc(x)+'\">'+esc(x.split('|')[0])+'</button>').join('')+'</div></section>').join('')+'</div>'}\ndocument.addEventListener('click',e=>{const b=e.target.closest('[data-quick]');if(!b)return;const panel=document.getElementById('quick-panel');if(!panel)return;const x=b.dataset.quick;if(x==='BACK'){panel.outerHTML=quickLinksView().split('<div id=\"quick-panel\">')[1] ? '<div id=\"quick-panel\">'+quickLinksView().split('<div id=\"quick-panel\">')[1] : '';return;}const [name,fields]=x.split('|');panel.innerHTML='<button type=\"button\" data-quick=\"BACK\">← Back to Quick Links</button><section class=\"card\"><h3>'+esc(name)+'</h3><p>Local roleplay worksheet — not connected to live CAD.</p><form id=\"quick-worksheet\"><div class=\"formgrid\">'+(fields||'Notes').split(',').map((f,i)=>'<div><label for=\"quick-'+i+'\">'+esc(f)+'</label><input id=\"quick-'+i+'\" name=\"'+esc(f)+'\" maxlength=\"500\"></div>').join('')+'</div><button type=\"button\" data-quick-copy>Copy worksheet</button></form>'+(name==='Reporting'?'<button data-action=\"nav\" data-id=\"Reports\">Open Reports</button>':'')+'</section>';});\ndocument.addEventListener('click',async e=>{if(!e.target.closest('[data-quick-copy]'))return;const f=document.getElementById('quick-worksheet');if(f)try{await navigator.clipboard.writeText(Array.from(new FormData(f),([k,v])=>k+': '+v).join('\\n'));e.target.textContent='Copied';}catch{e.target.textContent='Copy unavailable';}});\n")
p=Path('static/style.css');p.write_text(p.read_text()+'.quick-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:8px}.quick-grid button{min-height:72px;background:linear-gradient(#f8fafc,#c5d0db);color:#243647;border:1px solid #aab8c6;border-radius:4px}.quick-group h3{border-bottom:1px solid #b9c5d0;padding-bottom:8px}')

p=Path('static/style.css');p.write_text(p.read_text()+'.division-tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:16px;margin-top:16px}.division-tile{display:flex;flex-direction:column;gap:12px;text-align:left;padding:24px;min-height:150px;background:#103b2b;color:white;border:1px solid #d4af52;border-radius:12px}.division-tile span{font-size:11px;color:#e4c879}.division-tile strong{font-size:21px}.division-tile small{color:#e5eee7}')

p=Path('app.py');s=p.read_text()
s=rep(s,'import division_center\n','import division_center\nimport division_applications\n')
s=rep(s,'        police_review.migrate(c)','        police_review.migrate(c)\n        division_applications.migrate(c)')
s=rep(s,"        out['division_list']=division_center.state(c,u,ROLE_LEVELS)","        out['division_list']=division_center.state(c,u,ROLE_LEVELS)\n        out['division_applications']=division_applications.state(c,u,ROLE_LEVELS,rows)")
s=rep(s,"        if a=='police-report-create':","        if a=='division-application-submit':\n            return division_applications.submit(c,u,d,ROLE_LEVELS,require,audit,now)\n        if a=='division-application-review':\n            return division_applications.review(c,u,d,ROLE_LEVELS,require,audit,now,one,integer)\n        if a=='police-report-create':")
p.write_text(s)
p=Path('static/style.css');p.write_text(p.read_text()+'''
.division-application{max-width:920px;margin:16px auto;padding:24px}.division-application h3{background:#e5eee7;color:#103b2b;border-left:4px solid #b99a45;padding:12px;margin-top:24px}.division-question{border:1px solid #c9d6ce;border-radius:9px;margin:14px 0;padding:12px}.division-question legend{font-weight:600;padding:0 6px}.division-question label,.division-certify{display:flex;align-items:center;gap:10px;padding:9px}.division-question input,.division-certify input{width:auto;min-width:16px}.division-application textarea{width:100%;margin-bottom:14px}.division-application h4{margin-bottom:4px}
''')

p=Path('app.py');s=p.read_text()
s=rep(s,'import division_applications\n','import division_applications\nimport division_forms\n')
s=rep(s,'        division_applications.migrate(c)','        division_applications.migrate(c)\n        division_forms.migrate(c)')
s=rep(s,"        out['division_applications']=division_applications.state(c,u,ROLE_LEVELS,rows)","        out['division_applications']=division_applications.state(c,u,ROLE_LEVELS,rows)\n        out['division_forms']=division_forms.state(c,u,ROLE_LEVELS,rows,out['division_list'])")
s=rep(s,"        if a=='division-application-submit':","        if a=='division-form-submit':\n            return division_forms.submit(c,u,d,ROLE_LEVELS,require,audit,now)\n        if a=='division-form-review':\n            return division_forms.review(c,u,d,ROLE_LEVELS,require,audit,now,one,integer)\n        if a=='division-application-submit':")
p.write_text(s)
p=Path('static/app.js');s=p.read_text()
s=rep(s,"case 'Division List':return divisionCenterView();","case 'Divisional Application Review':return divisionApplicationReviewView();\ncase 'Form Review':return divisionFormReviewView();\ncase 'Division List':return divisionCenterView();")
s=rep(s,"...(policeAccess()?[['Reports','Radio SOP','Quick Links']]:[]),['Division List']","...(policeAccess()?[['Reports','Radio SOP','Quick Links']]:[]),['Division List'],...(S.division_applications?.command?[['Divisional Application Review','Form Review']]:[])")
p.write_text(s)

p=Path('app.py');s=p.read_text()
s=rep(s,'import division_forms\n','import division_forms\nimport personnel_unit\n')
s=rep(s,'        division_forms.migrate(c)','        division_forms.migrate(c)\n        personnel_unit.migrate(c)')
s=rep(s,"        out['division_forms']=division_forms.state(c,u,ROLE_LEVELS,rows,out['division_list'])","        out['division_forms']=division_forms.state(c,u,ROLE_LEVELS,rows,out['division_list'])\n        out['personnel_unit']=personnel_unit.state(c,u,ROLE_LEVELS,rows)")
s=rep(s,"        if a=='division-form-submit':","        if a=='personnel-ride-create':\n            return personnel_unit.create_ride(c,u,d,ROLE_LEVELS,require,one,integer,audit,now)\n        if a=='personnel-log-create':\n            return personnel_unit.create_log(c,u,d,require,audit,now)\n        if a=='personnel-log-review':\n            return personnel_unit.review_log(c,u,d,ROLE_LEVELS,require,one,integer,audit,now)\n        if a=='division-form-submit':")
s=rep(s,"threading.Thread(target=division_strike_notice.worker,args=(db,),daemon=True,name='division-strike-notice').start();","threading.Thread(target=division_strike_notice.worker,args=(db,),daemon=True,name='division-strike-notice').start(); threading.Thread(target=personnel_unit.worker,args=(db,),daemon=True,name='personnel-ride-notice').start();")
p.write_text(s)
p=Path('static/app.js');s=p.read_text()
s=rep(s,"case 'Quick Links':return quickLinksView();","case 'Ride Along':return rideAlongView();\ncase 'Activity Log':return activityLogView();\ncase 'Activity Log Review':return activityLogReviewView();")
s=rep(s,"...(policeAccess()?[['Reports','Radio SOP','Quick Links']]:[])","...(policeAccess()?[['Reports','Radio SOP']]:[]),['Ride Along','Activity Log',...(S.personnel_unit?.command?['Activity Log Review']:[])]")
s=rep(s,"case 'My Files':return disciplineView(true);","case 'My Files':return disciplineView(true)+personnelFileAdditions();")
p.write_text(s+'\n'+Path('personnel_unit_ui.js').read_text())

p=Path('static/style.css');p.write_text(p.read_text()+'''
.recruitment-form{padding:0;overflow:hidden;border:1px solid #d3dfd6;background:#fff;color:#203c2d}.recruitment-banner{background:#103b2b;color:white;border-bottom:4px solid #d4af52;padding:24px 28px}.recruitment-banner h2{color:white;margin:14px 0 4px;font-size:clamp(24px,4vw,36px)}.recruitment-banner p{color:#d6e7db;margin:0}.recruitment-banner .eyebrow{color:#e7cf83;margin-top:16px}.recruitment-brand .brand{color:white;border:0;padding:0}.recruitment-brand .brand small{color:#e3e9e4}.recruitment-brand img{max-width:76px;max-height:76px;object-fit:contain}.recruitment-metrics{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));background:#f2f6f3;border-bottom:1px solid #d3dfd6;padding:16px 24px;gap:12px}.recruitment-metrics div{display:flex;flex-direction:column;gap:4px}.recruitment-metrics strong{font-size:24px;color:#103b2b}.recruitment-metrics small{color:#526a5b}.recruitment-form>p,.recruitment-form>button{margin:16px 24px}.recruitment-form form{padding:0 24px 24px}.recruitment-fields{padding:0;border:0;min-width:0;margin:0}.recruitment-fields h3{border-radius:6px;letter-spacing:.025em}.recruitment-fields textarea{background:#f8faf9;border:1px solid #c8d7cd;border-radius:8px;padding:12px}.recruitment-fields .division-question{background:#f8faf9}.recruitment-fields .division-question label{background:white;border:1px solid #e0e8e2;border-radius:6px;margin:5px 0}.recruitment-submit{width:100%;margin-top:12px;padding:14px}.recruitment-notice{color:#526a5b;font-size:14px}.recruitment-tile{border:2px solid #d4af52}.recruitment-form fieldset:disabled{opacity:.82}@media(max-width:600px){.recruitment-banner{padding:18px}.recruitment-form form{padding:0 14px 18px}.recruitment-metrics{padding:14px}.recruitment-metrics strong{font-size:20px}}
''')

p=Path('app.py');s=p.read_text()
s=rep(s,"        if a=='division-application-submit':\n            return division_applications.submit(c,u,d,ROLE_LEVELS,require,audit,now)","        if a=='division-quiz-start':\n            return division_applications.start(c,u,d,ROLE_LEVELS,require)\n        if a=='division-quiz-answer':\n            return division_applications.answer(c,u,d,ROLE_LEVELS,require,audit,now)")
p.write_text(s)

# Hide the old external application page even when reached by a stale navigation state.
p=Path('static/app.js');s=p.read_text()
import re
legacy=re.compile(r"case\s+(['\"])(?:Applications?|Application (?:Center|Centre|Forms?|Portal|Hub)|Microsoft Forms?|Department Applications?)\1\s*:",re.I)
s=legacy.sub(lambda m:m.group(0)+"return heading('Applications','Legacy Microsoft Forms applications have been retired.')+'<section class=\"card\"><p>Open Division List to apply directly through the MDPD portal.</p><button type=\"button\" data-action=\"nav\" data-id=\"Division List\">Open Division List</button></section>';",s)
p.write_text(s)

p=Path('static/app.js');s=p.read_text()
s=rep(s,"['Division List'],...(S.division_applications?.command?", "...(S.division_list?.eligible||S.division_list?.command?[['Division List']]:[]),...(S.division_applications?.command?")
s=rep(s,"let b=matches.shift();if(!b){b=document.createElement('button');b.type='button';b.className='navbtn';side.append(b);}b.dataset.action='nav';b.dataset.id='Division List';b.textContent='Division List';for(const duplicate of matches)duplicate.remove();","if(S.division_list?.eligible||S.division_list?.command){let b=matches.shift();if(!b){b=document.createElement('button');b.type='button';b.className='navbtn';side.append(b);}b.dataset.action='nav';b.dataset.id='Division List';b.textContent='Division List';}for(const duplicate of matches)duplicate.remove();")
p.write_text(s)

p=Path('static/style.css');p.write_text(p.read_text()+'''
.recruitment-fields[hidden]{display:none!important}.recruitment-stepper{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin:16px 0}.recruitment-stepper span{padding:10px;border:1px solid #d3dfd6;border-radius:8px;font-size:13px;color:#526a5b}.recruitment-stepper span[aria-current=step]{background:#103b2b;color:white;border-color:#103b2b}.recruitment-actions{display:flex;justify-content:space-between;flex-wrap:wrap;gap:12px;margin-top:16px}.recruitment-warning{border:1px solid #d4af52;border-left:4px solid #b99a45;padding:14px;background:#fff9e8;border-radius:8px;color:#55471e;margin:16px 0}.recruitment-warning h3{background:none;border:0;padding:0;margin:0;color:#55471e}.recruitment-study details{border:1px solid #d3dfd6;padding:12px;margin:8px 0;border-radius:8px}.quiz-option{display:flex;align-items:center;gap:10px;padding:8px;border:1px solid #d3dfd6;border-radius:8px;margin:8px 0}.quiz-option label{flex:1;margin:0}.quiz-option button{font-size:12px;white-space:nowrap}.quiz-option.eliminated label span{text-decoration:line-through;opacity:.55}.recruitment-progress{padding:20px 24px}.recruitment-progress progress{display:block;width:100%;height:12px;margin:12px 0;accent-color:#103b2b}.recruitment-success{padding:32px;text-align:center}@media(max-width:600px){.quiz-option{flex-wrap:wrap}.recruitment-stepper span{font-size:11px;padding:8px}}
''')

p=Path('app.py');s=p.read_text()
s=rep(s,'import personnel_unit\n','import personnel_unit\nimport coursework\n')
s=rep(s,'        personnel_unit.migrate(c)','        personnel_unit.migrate(c)\n        coursework.migrate(c)')
s=rep(s,"        out['personnel_unit']=personnel_unit.state(c,u,ROLE_LEVELS,rows)","        out['personnel_unit']=personnel_unit.state(c,u,ROLE_LEVELS,rows)\n        out['coursework']=coursework.state(c,u,ROLE_LEVELS,rows)")
s=rep(s,"        if a=='personnel-ride-create':","        if a.startswith('course-'):\n            return coursework.mutate(a,c,u,d,ROLE_LEVELS,require,one,rows,integer,audit,now)\n        if a=='personnel-ride-create':")
s=rep(s,"2800000 if path=='/api/roster-upload' else 1500000 if path=='/api/profile-avatar' else 100000","2900000 if path=='/api/course-submit' else 2800000 if path=='/api/roster-upload' else 1500000 if path=='/api/profile-avatar' else 100000")
p.write_text(s)
p=Path('static/app.js');s=p.read_text()
s=rep(s,"case 'Ride Along':return rideAlongView();","case 'Departmental Class Assignments':return courseworkView();\ncase 'Ride Along':return rideAlongView();")
s=rep(s,"['Ride Along','Activity Log',...(S.personnel_unit?.command?['Activity Log Review']:[])]","['Ride Along','Activity Log',...(S.personnel_unit?.command?['Activity Log Review']:[])],...(S.coursework?.eligible?[['Departmental Class Assignments']]:[])")
p.write_text(s+'\n'+Path('coursework_ui.js').read_text())
p=Path('static/style.css');p.write_text(p.read_text()+'''
.course-module summary{display:flex;align-items:center;justify-content:space-between;gap:12px;cursor:pointer;padding:12px;background:#e9f0eb;color:#103b2b;border-radius:6px}.course-module summary small,.course-item small{display:block;font-size:12px;color:#526a5b}.course-item{display:flex;width:100%;text-align:left;align-items:center;justify-content:space-between;gap:12px;padding:14px;border:1px solid #d3dfd6;background:#fff;color:#203c2d;margin:8px 0;border-radius:6px}.course-status{font-size:12px;font-weight:600}.course-instructions{padding:20px 24px}.course-question-editor{margin:12px 0;border:1px solid #d3dfd6;padding:14px;border-radius:8px}.course-question-editor legend{font-weight:700}.course-question-editor label{display:block}.course-question-editor input,.course-question-editor textarea{width:100%}[data-course-questions][hidden]{display:none!important}.course-module .pre,.course-instructions .pre{white-space:pre-wrap;overflow-wrap:anywhere}
''')
