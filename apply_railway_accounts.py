from pathlib import Path
def rep(s,a,b):
    assert a in s, a
    return s.replace(a,b,1)
p=Path('app.py');s=p.read_text()
s=rep(s,"        if 'display_name' not in", "        if 'must_complete_profile' not in {row['name'] for row in c.execute('PRAGMA table_info(users)')}:\n            c.execute('ALTER TABLE users ADD COLUMN must_complete_profile INTEGER NOT NULL DEFAULT 0')\n        if 'display_name' not in")
s=rep(s,"        for d in DIVISIONS:",'''        if not one(c,"SELECT value FROM settings WHERE key='railway_seed_v1'"):
            for username,rank,level,env,change,profile,call in [('J.Prince','Chief',7,'MDPD_TEMP_PASSWORD',1,0,'1L-01'),('ARichards','Captain',5,'MDPD_CAPTAIN_PASSWORD',0,1,'1L-05')]:
                pw=os.environ.get(env)
                if not pw: raise RuntimeError('Missing required environment variable '+env)
                c.execute('INSERT OR IGNORE INTO users(username,password,discord,fivem,rank,callsign,level,must_change,created,display_name,must_complete_profile) VALUES(?,?,?,?,?,?,?,?,?,?,?)',(username,hashpw(pw),username,username,rank,call,level,change,now(),username,profile))
            c.execute("INSERT INTO settings VALUES('railway_seed_v1','1')")
        for d in DIVISIONS:''')
s=rep(s,"'must_change','display_name')}","'must_change','display_name','must_complete_profile')}")
s=rep(s,"if u['must_change'] else self.state(c,u,s)","if u['must_change'] or u['must_complete_profile'] else self.state(c,u,s)")
s=rep(s,"                if method=='GET' and path=='/api/roster.pdf':","                require(not u['must_complete_profile'] or (path=='/api/profile-setup' and method=='POST'),'Complete your profile before accessing the portal.')\n                if method=='GET' and path=='/api/roster.pdf':")
s=rep(s,"        if a=='profile-name':","        if a=='profile-setup':\n            require(u['must_complete_profile'] and not u['must_change']); c.execute('UPDATE users SET display_name=?,discord=?,fivem=?,must_complete_profile=0 WHERE id=?',(val(d,'display_name',100),val(d,'discord',100),val(d,'fivem',100),u['id'])); audit(c,u,'Profile completed','Own account'); return\n        if a=='profile-name':")
s=rep(s,"            p=password(d)\n            if a=='access-approve':","            p=os.environ['MDPD_TEMP_PASSWORD']\n            if a=='access-approve':")
p.write_text(s)
p=Path('static/app.js');s=p.read_text()
s=rep(s,"if(S.user.must_change){passwordGate();return}","if(S.user.must_change){passwordGate();return}if(S.user.must_complete_profile){profileGate();return}")
s=rep(s,'field(\'password\',\'Temporary password (10+ characters)\',\'\',\'password\',\'required minlength="10" autocomplete="new-password"\')', "\'<p>Temporary password is assigned automatically.</p>\'")
s+="\nfunction profileGate(){app.innerHTML=`<div class=\"public\"><header class=\"pubnav\">${brand()}${btn('Sign out','logout')}</header><main class=\"password-gate\"><div class=\"panel\"><h2>Complete your profile</h2><p>Rank: ${esc(S.user.rank)} · Access level: ${esc(S.user.level)} (assigned by command)</p><form data-endpoint=\"profile-setup\">${field('display_name','Display name')}${field('discord','Discord name')}${field('fivem','FiveM name')}<div class=\"formerror\"></div><button class=\"primary\" type=\"submit\">Save profile &amp; continue</button></form></div></main></div>`}\n"
p.write_text(s)

# Chief-only onboarding information. No password hashes or stored passwords are exported.
p=Path('app.py');s=p.read_text()
s=rep(s,"        if 'must_complete_profile' not in",'''        if 'onboarding_download' not in {row['name'] for row in c.execute('PRAGMA table_info(users)')}:
            c.execute('ALTER TABLE users ADD COLUMN onboarding_download INTEGER NOT NULL DEFAULT 0')
        if 'must_complete_profile' not in''')
s=rep(s,"        for d in DIVISIONS:",'''        if not one(c,"SELECT value FROM settings WHERE key='onboarding_seed_eligibility_v2'"):
            # Existing seeded accounts require positive evidence of no successful login.
            # Preserve all restrictions when historic audit evidence is incomplete.
            audit_columns={row['name'] for row in c.execute('PRAGMA table_info(audit)')}
            if {'actor_id','action'}.issubset(audit_columns):
                c.execute("""UPDATE users SET onboarding_download=1 WHERE lower(username)='j.prince' AND active=1 AND deleted=0 AND must_change=1 AND NOT EXISTS(SELECT 1 FROM audit WHERE actor_id=users.id AND lower(action)='login')""")
            c.execute("INSERT INTO settings(key,value) VALUES('onboarding_seed_eligibility_v2','1')")
        for d in DIVISIONS:''')
s=rep(s,"audit(c,a,'Login','Portal session started');","c.execute('UPDATE users SET onboarding_download=0 WHERE id=?',(a['id'],)); audit(c,a,'Login','Portal session started');")
s=rep(s,"            if a=='access-approve': c.execute",'''            c.execute('UPDATE users SET onboarding_download=? WHERE username=?',(int(p=='welcome101'),fields[0]))
            if a=='access-approve': c.execute''')
s=rep(s,"        if a=='profile-name':",'''        if a=='onboarding-download':
            require(n==7 and u['username'].lower()=='acrp')
            t=target(c,i())
            require(t['active'] and t['must_change'] and t['onboarding_download'],'Download restricted: account already logged in or eligibility cannot be verified.',403)
            audit(c,u,'Onboarding instructions downloaded',t['username'])
            return {'username':t['username'],'notice':'Temporary password is welcome101 by default.'}
        if a=='profile-name':''')
s=rep(s,"        n=u['level']; out=","        n=u['level']; out=")
s=rep(s,"        return out\n    def mutate",'''        if n==7 and u['username'].lower()=='acrp':
            eligible={row['id'] for row in rows(c,'SELECT id FROM users WHERE active=1 AND deleted=0 AND must_change=1 AND onboarding_download=1')}
            for person in out['roster']: person['onboarding_download']=person['id'] in eligible
        return out
    def mutate''')
s=rep(s,"UPDATE users SET password=?,must_change=? WHERE id=?","UPDATE users SET password=?,must_change=?,onboarding_download=0 WHERE id=?")
p.write_text(s)
p=Path('static/app.js');s=p.read_text()
s=rep(s,"btn('Edit','account',x.id)+' '+btn('Reset password','reset',x.id)","btn('Edit','account',x.id)+' '+btn('Reset password','reset',x.id)+(n()===7&&S.user.username.toLowerCase()==='acrp'?' '+(x.onboarding_download?btn('Download account information','onboarding-download',x.id):'<span class=\"muted\">Download restricted — already logged in or eligibility unverified</span>'):'')")
s=rep(s,"case 'profile-name':modal(",'''case 'onboarding-download':{if(n()!==7||S.user.username.toLowerCase()!=='acrp')return;const info=await api('onboarding-download',{id});showOnboardingDownload(info);return;}
case 'profile-name':modal(''')
p.write_text(s)

p=Path('static/app.js')
p.write_text(p.read_text()+"\nfunction onboardingPdf(info){\n const escPdf=v=>String(v).replace(/[^\\x20-\\x7E]/g,'?').replace(/[\\\\()]/g,m=>'\\\\'+m);\n const text=(x,y,size,value,bold=false,color='0.10 0.16 0.24')=>'BT /'+(bold?'F2':'F1')+' '+size+' Tf '+color+' rg 1 0 0 1 '+x+' '+y+' Tm ('+escPdf(value)+') Tj ET\\n';\n const rect=(x,y,w,h,color)=>color+' rg '+x+' '+y+' '+w+' '+h+' re f\\n';\n let stream=rect(0,0,612,792,'1 1 1')+rect(0,580,612,212,'0.08 0.14 0.23')+rect(42,620,64,4,'0.55 0.72 0.84');\n stream+=text(42,738,10,'ATLANTIC COAST ROLEPLAY',true,'0.75 0.83 0.90')+text(42,695,23,'MIAMI-DADE POLICE',true,'1 1 1')+text(42,666,23,'DEPARTMENT',true,'1 1 1')+text(42,596,10,'PERSONNEL ACCOUNT INFORMATION',true,'1 1 1');\n stream+=text(42,541,11,'ACCOUNT ACCESS',true)+rect(42,344,528,170,'0.94 0.96 0.98');\n stream+=text(62,486,10,'USERNAME',true)+text(62,450,26,info.username,true)+rect(62,431,488,1,'0.80 0.84 0.88')+text(62,406,10,'DEFAULT PASSWORD NOTICE',true)+text(62,373,15,info.notice,true);\n stream+=text(42,307,13,'First-login security',true)+text(42,282,11,'Change your temporary password when you first sign in.')+text(42,263,11,'Keep this document confidential.');\n stream+=rect(42,157,528,72,'0.08 0.14 0.23')+text(62,201,13,'MDPD Personnel Portal',true,'1 1 1')+text(62,179,11,'Sign in through the official personnel portal',false,'0.83 0.88 0.94');\n stream+=rect(42,92,528,1,'0.80 0.84 0.88')+text(42,71,9,'CONFIDENTIAL  /  DEPARTMENT ADMINISTRATION',true)+text(42,52,9,'Integrity - Professionalism - Commitment');\n const objects=['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Kids [3 0 R] /Count 1 >>','<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R /F2 5 0 R >> >> /Contents 6 0 R >>','<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>','<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>','<< /Length '+stream.length+' >>\\nstream\\n'+stream+'endstream'];\n let pdf='%PDF-1.4\\n',offsets=[0];\n objects.forEach((obj,i)=>{offsets.push(pdf.length);pdf+=(i+1)+' 0 obj\\n'+obj+'\\nendobj\\n';});\n const xref=pdf.length;pdf+='xref\\n0 '+offsets.length+'\\n0000000000 65535 f \\n'+offsets.slice(1).map(x=>String(x).padStart(10,'0')+' 00000 n \\n').join('')+'trailer\\n<< /Size '+offsets.length+' /Root 1 0 R >>\\nstartxref\\n'+xref+'\\n%%EOF\\n';\n return new Blob([pdf],{type:'application/pdf'});\n}\n")

p=Path('static/app.js')
p.write_text(p.read_text()+"\nfunction showOnboardingDownload(info){\n const blob=onboardingPdf(info);\n const filename='MDPD-Account-Information-'+String(info.username).replace(/[^a-zA-Z0-9._-]/g,'_').slice(0,64)+'.pdf';\n const file=new File([blob],filename,{type:'application/pdf'});\n const url=URL.createObjectURL(blob);\n const dialog=document.createElement('dialog');\n dialog.setAttribute('aria-label','Save account information PDF');\n const title=document.createElement('h2'); title.textContent='Save account PDF';\n const description=document.createElement('p'); description.textContent='Your account information PDF is ready. Save it to your device, or use the share menu and select Save to Files. Keep this document confidential.';\n const actions=document.createElement('div'); actions.className='actions'; actions.style.cssText='display:flex;flex-wrap:wrap;gap:12px;align-items:center;margin:20px 0';\n const download=document.createElement('a'); download.href=url; download.download=filename; download.textContent='Download PDF'; download.className='primary'; download.style.cssText='display:inline-block;padding:12px 16px;border-radius:8px;background:#14243a;color:white;text-decoration:none';\n const preview=document.createElement('a'); preview.href=url; preview.target='_blank'; preview.rel='noopener'; preview.textContent='Open PDF'; preview.style.cssText='padding:12px';\n const notice=document.createElement('p'); notice.setAttribute('role','status');\n actions.appendChild(download);\n if(typeof navigator.share==='function'&&typeof navigator.canShare==='function'&&navigator.canShare({files:[file]})){\n   const share=document.createElement('button'); share.type='button'; share.textContent='Save / Share to Files';\n   share.addEventListener('click',async()=>{try{await navigator.share({files:[file]});}catch(err){if(err.name!=='AbortError')notice.textContent='Use Download PDF or Open PDF, then save from your browser.';}});\n   actions.appendChild(share);\n }\n actions.appendChild(preview);\n const close=document.createElement('button'); close.type='button'; close.textContent='Done'; close.addEventListener('click',()=>dialog.close());\n dialog.append(title,description,actions,notice,close);\n document.body.appendChild(dialog);\n dialog.addEventListener('close',()=>{dialog.remove();setTimeout(()=>URL.revokeObjectURL(url),120000);},{once:true});\n dialog.showModal();\n}\n")
