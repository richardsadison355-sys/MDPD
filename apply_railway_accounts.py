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
            require(n==7)
            t=target(c,i())
            require(t['active'] and t['must_change'] and t['onboarding_download'],'Download restricted: account already logged in or eligibility cannot be verified.',403)
            audit(c,u,'Onboarding instructions downloaded',t['username'])
            return {'username':t['username'],'notice':'Temporary password is welcome101 by default.'}
        if a=='profile-name':''')
s=rep(s,"        n=u['level']; out=","        n=u['level']; out=")
s=rep(s,"        return out\n    def mutate",'''        if n==7:
            eligible={row['id'] for row in rows(c,'SELECT id FROM users WHERE active=1 AND deleted=0 AND must_change=1 AND onboarding_download=1')}
            for person in out['roster']: person['onboarding_download']=person['id'] in eligible
        return out
    def mutate''')
s=rep(s,"UPDATE users SET password=?,must_change=? WHERE id=?","UPDATE users SET password=?,must_change=?,onboarding_download=0 WHERE id=?")
p.write_text(s)
p=Path('static/app.js');s=p.read_text()
s=rep(s,"btn('Edit','account',x.id)+' '+btn('Reset password','reset',x.id)","btn('Edit','account',x.id)+' '+btn('Reset password','reset',x.id)+(n()===7?' '+(x.onboarding_download?btn('Download account information','onboarding-download',x.id):'<span class=\"muted\">Download restricted — already logged in or eligibility unverified</span>'):'')")
s=rep(s,"case 'profile-name':modal(",'''case 'onboarding-download':{if(n()!==7)return;const info=await api('onboarding-download',{id});const file=new Blob(['Username: '+info.username+'\\n'+info.notice+'\\n'],{type:'text/plain;charset=utf-8'});const url=URL.createObjectURL(file);const link=document.createElement('a');link.href=url;link.download='MDPD-Account-Information.txt';document.body.appendChild(link);link.click();link.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);return;}
case 'profile-name':modal(''')
p.write_text(s)
