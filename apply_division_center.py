from pathlib import Path
def rep(s,a,b):
    assert s.count(a)==1,'Division patch mismatch: '+a[:100]
    return s.replace(a,b,1)
p=Path('app.py');s=p.read_text()
s=rep(s,'import discord_auth\n','import discord_auth\nimport division_center\n')
s=rep(s,"                if method=='GET' and path=='/api/roster.pdf':","                if method=='GET' and path in ('/api/division-center','/api/division-list'):\n                    return division_center.serve_center(self,c,u,ROLE_LEVELS,require)\n                if method=='GET' and path.startswith('/api/division-list/'):\n                    return division_center.serve_detail(self,c,u,ROLE_LEVELS,path,require)\n                if method=='GET' and path.startswith('/api/division-pdf/'):\n                    return division_center.serve(self,c,u,ROLE_LEVELS,path,require)\n                if method=='GET' and path=='/api/roster.pdf':")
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
s=rep(s,'/app.js?v=discord-login-fix-17','/app.js?v=division-list-routing-23')
p.write_text(s)

# Queue a private notice in the same transaction as a newly issued strike.
p=Path('app.py');s=p.read_text()
s=rep(s,'import division_center\n','import division_center\nimport division_strike_notice\n')
s=rep(s,"            c.execute('INSERT INTO discipline(user_id,issuer_id,kind,reason,policy,corrective,issued,expires) VALUES(?,?,?,?,?,?,?,?)',(t['id'],u['id'],kind,reason,policy,corrective,issued,issued+DISCIPLINE_RETENTION))","            record=c.execute('INSERT INTO discipline(user_id,issuer_id,kind,reason,policy,corrective,issued,expires) VALUES(?,?,?,?,?,?,?,?)',(t['id'],u['id'],kind,reason,policy,corrective,issued,issued+DISCIPLINE_RETENTION))\n            if kind=='Strike':division_strike_notice.enqueue(c,record.lastrowid,t['id'])")
s=rep(s,"threading.Thread(target=discipline_sweeper,daemon=True,name='discipline-retention').start();","threading.Thread(target=discipline_sweeper,daemon=True,name='discipline-retention').start(); threading.Thread(target=division_strike_notice.worker,args=(db,),daemon=True,name='division-strike-notice').start();")
p.write_text(s)
