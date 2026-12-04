from pathlib import Path
def rep(s,a,b):
    assert s.count(a)==1,'Division patch mismatch: '+a[:100]
    return s.replace(a,b,1)
p=Path('app.py');s=p.read_text()
s=rep(s,'import discord_auth\n','import discord_auth\nimport division_center\n')
s=rep(s,"        out['discord']=discord_auth.state(c,u,s,ROLE_LEVELS,one,rows)","        out['discord']=discord_auth.state(c,u,s,ROLE_LEVELS,one,rows)\n        out['division_center']=division_center.state(c,u,ROLE_LEVELS)")
s=rep(s,"                if method=='GET' and path=='/api/roster.pdf':","                if method=='GET' and path.startswith('/api/division-pdf/'):\n                    return division_center.serve(self,c,u,ROLE_LEVELS,path,require)\n                if method=='GET' and path=='/api/roster.pdf':")
p.write_text(s)
p=Path('static/app.js');s=p.read_text()
s=rep(s,"case 'Radio SOP':","case 'Division Document Center':return divisionCenterView();\ncase 'Radio SOP':")
s=rep(s," const buttons=[...side.querySelectorAll('.navbtn[data-action=\"nav\"][data-id]')];"," if(!side.querySelector('[data-id=\"Division Document Center\"]')){const b=document.createElement('button');b.type='button';b.className='navbtn';b.dataset.action='nav';b.dataset.id='Division Document Center';b.textContent='Division Document Center';const existing=side.querySelector('.navbtn[data-id=\"Divisions\"]');if(existing)existing.after(b);else side.append(b);}\n const buttons=[...side.querySelectorAll('.navbtn[data-action=\"nav\"][data-id]')];")
p.write_text(s+'\n'+Path('division_center_ui.js').read_text())
p=Path('static/style.css');p.write_text(p.read_text()+'''
.division-intro{border-left:4px solid #d4af52}.division-document-card{margin-top:16px}.division-document-title{display:flex;justify-content:space-between;gap:16px;align-items:center;border-bottom:1px solid #d5dfd7;padding-bottom:12px;margin-bottom:12px}.division-document-title h3,.division-document-title p{margin:4px 0}.division-document-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,245px),1fr));gap:12px}.division-file{display:flex;gap:12px;align-items:flex-start;border:1px solid #d5dfd7;border-radius:9px;padding:14px}.division-file p{margin:6px 0}.division-pdf-label{background:#e5eee7;color:#103b2b;font-size:11px;font-weight:700;border-radius:6px;padding:8px}.division-role-list{display:flex;flex-wrap:wrap;gap:6px}
''')
p=Path('static/index.html');s=p.read_text();s=rep(s,'/app.js?v=discord-rank-labels-16','/app.js?v=division-center-1');s=rep(s,'/style.css?v=discord-rank-labels-9','/style.css?v=division-center-1');p.write_text(s)
