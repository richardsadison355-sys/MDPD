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
