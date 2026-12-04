from pathlib import Path
def replace(s, old, new):
    if old not in s:
        raise RuntimeError('Expected source not found: '+old[:100])
    return s.replace(old, new)
p=Path('app.py'); s=p.read_text(encoding='utf-8')
s=replace(s,"        if not one(c,\"SELECT id FROM users WHERE level=7\"):",'''        if 'display_name' not in {row['name'] for row in c.execute('PRAGMA table_info(users)')}:
            c.execute("ALTER TABLE users ADD COLUMN display_name TEXT NOT NULL DEFAULT ''")
            c.execute("UPDATE users SET display_name=fivem WHERE display_name=''")
        if not one(c,"SELECT id FROM users WHERE level=7"):''')
s=replace(s,"        for d in DIVISIONS: c.execute",'''        if seed and not one(c,"SELECT value FROM settings WHERE key='chief_account_v2'"):
            original=one(c,'SELECT * FROM users WHERE id=?',(seed,))
            if original and original['username'].lower()=='acrp' and original['level']==7 and original['rank']=='Chief':
                c.execute('UPDATE users SET display_name=? WHERE id=?',('App Development Team',seed))
                if SECURE:
                    pw=os.environ.get('MDPD_CHIEF_PASSWORD','')
                    if not 16<=len(pw)<=128 or pw=='ARCP': raise RuntimeError('Configure a strong MDPD_CHIEF_PASSWORD in Render.')
                    if not checkpw(pw,original['password']):
                        c.execute('UPDATE users SET password=?,must_change=0 WHERE id=?',(hashpw(pw),seed))
                        c.execute('DELETE FROM sessions WHERE user_id=?',(seed,))
                audit(c,None,'Chief account repaired','Original Chief display name and hosted credential configuration checked')
            c.execute("INSERT INTO settings VALUES('chief_account_v2','1')")
        c.execute("UPDATE users SET display_name=fivem WHERE trim(display_name)=''")
        for d in DIVISIONS: c.execute''')
s=replace(s,"('id','username','discord','fivem','rank','callsign','level','division','active','must_change')","('id','username','discord','fivem','rank','callsign','level','division','active','must_change','display_name')")
s=replace(s,"rank,callsign(c,d),n,division)","rank,callsign(c,d),n,division,val(d,'display_name',100) if 'display_name' in d else val(d,'fivem',100))")
s=replace(s,"SELECT id,username,discord,fivem,rank,callsign,level,division,active FROM users","SELECT id,username,discord,fivem,rank,callsign,level,division,active,display_name FROM users")
s=replace(s,"SELECT id,discord,fivem,rank,callsign,division FROM users","SELECT id,discord,fivem,rank,callsign,division,display_name FROM users")
s=replace(s,"level=?,division=?,active=? WHERE id=?","level=?,division=?,display_name=?,active=? WHERE id=?")
s=replace(s,"INSERT INTO users(username,discord,fivem,rank,callsign,level,division,password,created) VALUES(?,?,?,?,?,?,?,?,?)","INSERT INTO users(username,discord,fivem,rank,callsign,level,division,display_name,password,created) VALUES(?,?,?,?,?,?,?,?,?,?)")
s=replace(s,"        if a=='password':","        if a=='profile-name':\n            require(n==7); display_name=val(d,'display_name',100); c.execute('UPDATE users SET display_name=? WHERE id=?',(display_name,u['id'])); audit(c,u,'Display name updated','Own account'); return\n        if a=='password':")
p.write_text(s,encoding='utf-8')
p=Path('static/app.js'); s=p.read_text(encoding='utf-8')
s=replace(s,'esc(S.user.fivem)','esc(S.user.display_name||S.user.fivem)')
s=replace(s,'${u.fivem}.','${u.display_name||u.fivem}.')
s=replace(s,'<h3>${esc(u.fivem)}</h3>','<h3>${esc(u.display_name||u.fivem)}</h3><p>FiveM name: ${esc(u.fivem)}</p>${n()===7?btn(\'Edit display name\',\'profile-name\'): \'\'}')
s=replace(s,"['Call sign','FiveM name','Discord','Rank','Division'","['Call sign','Display name','FiveM name','Discord','Rank','Division'")
s=replace(s,'[esc(x.callsign),esc(x.fivem),esc(x.discord),tag(x.rank)','[esc(x.callsign),esc(x.display_name||x.fivem),esc(x.fivem),esc(x.discord),tag(x.rank)')
s=replace(s,"field('username','Login username',x.username||'')+","field('username','Login username',x.username||'')+field('display_name','Display name',x.display_name||x.fivem||'')+")
s=replace(s,"case 'account':accountModal(id);return;","case 'profile-name':modal('Edit display name','profile-name',field('display_name','Display name',S.user.display_name||S.user.fivem));return;case 'account':accountModal(id);return;")
p.write_text(s,encoding='utf-8')
