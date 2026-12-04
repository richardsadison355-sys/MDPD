from pathlib import Path
def rep(s,a,b):
    assert s.count(a)==1,'Discord source mismatch: '+a[:140]
    return s.replace(a,b,1)
p=Path('app.py');s=p.read_text()
s=rep(s,'import fto\n','import fto\nimport discord_auth\n')
s=rep(s,'        fto.migrate(c)','        fto.migrate(c)\n        discord_auth.migrate(c)')
s=rep(s,"u=one(c,'SELECT * FROM users WHERE id=? AND active=1',(s['user_id'],)); return u,s","u=one(c,'SELECT * FROM users WHERE id=? AND active=1',(s['user_id'],)); return discord_auth.verify_session(c,u,s,ROLE_LEVELS,one)")
s=rep(s,"    def log_message(self,fmt,*args): print('[MDPD]',self.address_string(),fmt%args,flush=True)","    def log_message(self,fmt,*args):\n        if urlparse(self.path).path=='/api/discord/callback': print('[MDPD] Discord OAuth callback',flush=True); return\n        print('[MDPD]',self.address_string(),fmt%args,flush=True)")
s=rep(s,"                u,s=self.session(c)\n","""                if method=='GET' and path=='/api/discord/callback':
                    return discord_auth.callback(self,c,ROLE_LEVELS,one,audit,now,hashpw)
                u,s=self.session(c)
                if method=='GET' and path in ('/api/discord/start','/api/discord/link'):
                    return discord_auth.start(self,c,u,s,path.endswith('/link'),ROLE_LEVELS)
""")
s=rep(s,"require(u,'Account inactive.',401); require(one(c,'SELECT token FROM sessions WHERE token=?',(s['token'],)),'Session expired.',401)","require(u,'Account inactive.',401); require(one(c,'SELECT token FROM sessions WHERE token=?',(s['token'],)),'Session expired.',401); u=discord_auth.cap_user(u,s['discord_rank'],ROLE_LEVELS) if 'discord_rank' in s else u")
s=rep(s,"        out['fto']=fto.state(c,u,ROLE_LEVELS,rows)","        out['discord']=discord_auth.state(c,u,s,ROLE_LEVELS,one,rows)\n        out['fto']=fto.state(c,u,ROLE_LEVELS,rows)")
s=rep(s,"        if a.startswith('fto-'):","        if a.startswith('discord-'):\n            return discord_auth.mutate(a,c,u,d,ROLE_LEVELS,require,one,integer,target,can_manage,audit,now)\n        if a.startswith('fto-'):")
s=rep(s,"threading.Thread(target=discipline_sweeper,daemon=True,name='discipline-retention').start();","threading.Thread(target=discipline_sweeper,daemon=True,name='discipline-retention').start(); threading.Thread(target=discord_auth.provision_worker,args=(db,ROLE_LEVELS,one,audit,now,hashpw),daemon=True,name='discord-account-provisioning').start();")
p.write_text(s)
p=Path('static/app.js');s=p.read_text()
s=rep(s,'<button class="primary" type="submit">Sign in to portal</button></form>','<button class="primary" type="submit">Sign in to portal</button></form>${discordLogin()}')
s=rep(s,"['Administration','Disciplinary Management',","['Administration','Discord Integration','Disciplinary Management',")
s=rep(s,"case 'My Profile':return","case 'Discord Integration':return discordIntegration();\ncase 'My Profile':return discordProfile()+")
s=rep(s,"case 'public-login':","case 'discord-load-roles':await discordLoadRoles();return;\ncase 'public-login':")
s=rep(s,'<main class="main">${view()}</main>','<main class="main">${discordNotice()}${view()}</main>')
p.write_text(s+'\n'+Path('discord_ui.js').read_text())
p=Path('static/index.html');s=p.read_text();p.write_text(rep(s,'/app.js?v=fto-1','/app.js?v=discord-profile-avatar-9'))
p=Path('static/style.css');p.write_text(p.read_text()+'\n.discord-login{margin-top:18px;padding-top:16px;border-top:1px solid var(--line)}.discord-button{display:inline-block;background:#5865f2;color:white!important;font-weight:700;text-decoration:none;border-radius:8px;padding:12px 16px;margin:8px 0;min-height:44px}.discord-login .discord-button{display:block;text-align:center}#discord-role-results{margin-top:16px}\n')

p=Path('static/style.css');p.write_text(p.read_text()+'\n.discord-avatar{width:46px;height:46px;object-fit:cover;border-radius:50%;border:2px solid #d4af52;background:#e4ece5;flex-shrink:0}.discord-avatar-slot{display:flex!important;align-items:center;gap:10px}.discord-header-avatar{display:inline-flex;align-items:center;flex-shrink:0}.discord-profile-heading{display:flex;align-items:center;gap:14px;margin-bottom:12px}.discord-profile-heading .discord-avatar{width:76px;height:76px}.discord-profile-heading h3,.discord-profile-heading p{margin:0}@media(max-width:520px){.discord-avatar-slot{gap:6px}.discord-avatar-slot .discord-avatar{width:34px;height:34px}}\n')
p=Path('static/index.html');s=p.read_text();p.write_text(s.replace('/style.css?v=mdpd-green-gold-1','/style.css?v=mdpd-green-gold-avatar-2'))

p=Path('static/style.css');p.write_text(p.read_text()+'\n.discord-avatar-fallback{display:inline-flex;align-items:center;justify-content:center;background:#123c2a;color:#f3e6bf;font-weight:700}\n')
p=Path('static/index.html');p.write_text(p.read_text().replace('/style.css?v=mdpd-green-gold-avatar-2','/style.css?v=mdpd-green-gold-avatar-3'))
