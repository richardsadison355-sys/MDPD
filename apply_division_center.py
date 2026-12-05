from pathlib import Path
def rep(s,a,b):
    assert s.count(a)==1,'Division patch mismatch: '+a[:100]
    return s.replace(a,b,1)
p=Path('app.py');s=p.read_text()
s=rep(s,'import discord_auth\n','import discord_auth\nimport division_center\n')
s=rep(s,"                if method=='GET' and path=='/api/roster.pdf':","                if method=='GET' and path=='/api/division-center':\n                    return division_center.serve_center(self,c,u,ROLE_LEVELS,require)\n                if method=='GET' and path.startswith('/api/division-pdf/'):\n                    return division_center.serve(self,c,u,ROLE_LEVELS,path,require)\n                if method=='GET' and path=='/api/roster.pdf':")
p.write_text(s)
p=Path('static/app.js');s=p.read_text()
s=rep(s,"case 'Radio SOP':","case 'Divisional Access Levels':return divisionCenterView();\ncase 'Radio SOP':")
# Replace existing division view when present, otherwise provide a new menu entry.
for name in ('Divisions','Division','Division Management'):
    anchor="case '"+name+"':"
    if s.count(anchor)==1:s=s.replace(anchor,anchor+"return divisionCenterView();",1)
s=rep(s," const buttons=[...side.querySelectorAll('.navbtn[data-action=\"nav\"][data-id]')];"," if(!side.querySelector('[data-id=\"Divisional Access Levels\"]')){const b=document.createElement('button');b.type='button';b.className='navbtn';b.dataset.action='nav';b.dataset.id='Divisional Access Levels';b.textContent='Divisional Access Levels';const existing=side.querySelector('.navbtn[data-id=\"Divisions\"],.navbtn[data-id=\"Division\"],.navbtn[data-id=\"Division Management\"]');if(existing)existing.replaceWith(b);else side.append(b);}\n const buttons=[...side.querySelectorAll('.navbtn[data-action=\"nav\"][data-id]')];")
p.write_text(s+'\n'+Path('division_center_ui.js').read_text())
p=Path('static/index.html');s=p.read_text()
s=rep(s,'/app.js?v=discord-login-fix-17','/app.js?v=supervisor-lt-clearance-22')
p.write_text(s)

# Queue a private notice in the same transaction as a newly issued strike.
p=Path('app.py');s=p.read_text()
s=rep(s,'import division_center\n','import division_center\nimport division_strike_notice\n')
s=rep(s,"            c.execute('INSERT INTO discipline(user_id,issuer_id,kind,reason,policy,corrective,issued,expires) VALUES(?,?,?,?,?,?,?,?)',(t['id'],u['id'],kind,reason,policy,corrective,issued,issued+DISCIPLINE_RETENTION))","            record=c.execute('INSERT INTO discipline(user_id,issuer_id,kind,reason,policy,corrective,issued,expires) VALUES(?,?,?,?,?,?,?,?)',(t['id'],u['id'],kind,reason,policy,corrective,issued,issued+DISCIPLINE_RETENTION))\n            if kind=='Strike':division_strike_notice.enqueue(c,record.lastrowid,t['id'])")
s=rep(s,"threading.Thread(target=discipline_sweeper,daemon=True,name='discipline-retention').start();","threading.Thread(target=discipline_sweeper,daemon=True,name='discipline-retention').start(); threading.Thread(target=division_strike_notice.worker,args=(db,),daemon=True,name='division-strike-notice').start();")
p.write_text(s)
