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
                if method=='GET' and path=='/api/profile-banner':
                    require(u and s,'Sign in required.',401)
                    return discord_auth.serve_banner(self,c,u,one)
                if method=='GET' and path=='/api/profile-avatar':
                    require(u and s,'Sign in required.',401)
                    return discord_auth.serve_avatar(self,c,u,one)
                if method=='GET' and path in ('/api/discord/start','/api/discord/link'):
                    return discord_auth.start(self,c,u,s,path.endswith('/link'),ROLE_LEVELS)
""")
s=rep(s,"require(u,'Account inactive.',401); require(one(c,'SELECT token FROM sessions WHERE token=?',(s['token'],)),'Session expired.',401)","require(u,'Account inactive.',401); require(one(c,'SELECT token FROM sessions WHERE token=?',(s['token'],)),'Session expired.',401); u=discord_auth.cap_user(u,s['discord_rank'],ROLE_LEVELS) if 'discord_rank' in s else u")
s=rep(s,"        out['fto']=fto.state(c,u,ROLE_LEVELS,rows)","        out['discord']=discord_auth.state(c,u,s,ROLE_LEVELS,one,rows)\n        out['fto']=fto.state(c,u,ROLE_LEVELS,rows)")
s=rep(s,"        if a.startswith('fto-'):","        if a=='profile-avatar':\n            return discord_auth.update_avatar(c,u,d,require,audit)\n        if a.startswith('discord-'):\n            return discord_auth.mutate(a,c,u,d,ROLE_LEVELS,require,one,integer,target,can_manage,audit,now)\n        if a.startswith('fto-'):")
s=rep(s,"threading.Thread(target=discipline_sweeper,daemon=True,name='discipline-retention').start();","threading.Thread(target=discipline_sweeper,daemon=True,name='discipline-retention').start(); threading.Thread(target=discord_auth.provision_worker,args=(db,ROLE_LEVELS,one,audit,now,hashpw),daemon=True,name='discord-account-provisioning').start();")
s=rep(s,"2800000 if path=='/api/roster-upload' else 100000","2800000 if path=='/api/roster-upload' else 1500000 if path=='/api/profile-avatar' else 100000")
p.write_text(s)
p=Path('static/app.js');s=p.read_text()
s=rep(s,'<button class="primary" type="submit">Sign in to portal</button></form>','<button class="primary" type="submit">Sign in to portal</button></form>${discordLogin()}')
s=rep(s,"['Administration','Disciplinary Management',","['Administration','Discord Integration','Disciplinary Management',")
s=rep(s,"case 'My Profile':return","case 'Discord Integration':return discordIntegration();\ncase 'My Profile':return discordProfile()+")
s=rep(s,"case 'public-login':","case 'discord-load-roles':await discordLoadRoles();return;\ncase 'public-login':")
s=rep(s,'<main class="main">${view()}</main>','<main class="main">${discordNotice()}${view()}</main>')
s=rep(s,"case 'profile-name':modal(","""case 'profile-avatar-upload':modal('Update profile picture','profile-avatar','<input type="hidden" name="mode" value="upload"><label>Choose a picture<input name="picture" type="file" accept="image/png,image/jpeg,image/webp,image/gif" required></label>','','Save picture','Images are cropped to a square. Maximum original file size: 8 MB.');return;
case 'profile-avatar-reset':modal('Restore Discord profile picture','profile-avatar','<input type="hidden" name="mode" value="discord"><p>Remove your custom image and use your linked Discord avatar again.</p>','','Restore picture');return;
case 'profile-name':modal(""")
s=rep(s,"try{if(f.dataset.endpoint==='roster-upload')","try{if(f.dataset.endpoint==='profile-avatar'&&d.mode==='upload'){d.picture=await prepareProfileAvatar(d.picture);}if(f.dataset.endpoint==='roster-upload')")
p.write_text(s+'\n'+Path('discord_ui.js').read_text())
p=Path('static/index.html');s=p.read_text();p.write_text(rep(s,'/app.js?v=fto-1','/app.js?v=discord-banner-exception-15'))
p=Path('static/style.css');p.write_text(p.read_text()+'\n.discord-login{margin-top:18px;padding-top:16px;border-top:1px solid var(--line)}.discord-button{display:inline-block;background:#5865f2;color:white!important;font-weight:700;text-decoration:none;border-radius:8px;padding:12px 16px;margin:8px 0;min-height:44px}.discord-login .discord-button{display:block;text-align:center}#discord-role-results{margin-top:16px}\n')

p=Path('static/style.css');p.write_text(p.read_text()+'\n.discord-avatar{width:46px;height:46px;object-fit:cover;border-radius:50%;border:2px solid #d4af52;background:#e4ece5;flex-shrink:0}.discord-avatar-slot{display:flex!important;align-items:center;gap:10px}.discord-header-avatar{display:inline-flex;align-items:center;flex-shrink:0}.discord-profile-heading{display:flex;align-items:center;gap:14px;margin-bottom:12px}.discord-profile-heading .discord-avatar{width:76px;height:76px}.discord-profile-heading h3,.discord-profile-heading p{margin:0}@media(max-width:520px){.discord-avatar-slot{gap:6px}.discord-avatar-slot .discord-avatar{width:34px;height:34px}}\n')
p=Path('static/index.html');s=p.read_text();p.write_text(s.replace('/style.css?v=mdpd-green-gold-1','/style.css?v=mdpd-green-gold-avatar-2'))

p=Path('static/style.css');p.write_text(p.read_text()+'\n.discord-avatar-fallback{display:inline-flex;align-items:center;justify-content:center;background:#123c2a;color:#f3e6bf;font-weight:700}\n')
p=Path('static/index.html');p.write_text(p.read_text().replace('/style.css?v=mdpd-green-gold-avatar-2','/style.css?v=mdpd-green-gold-avatar-3'))

p=Path('static/style.css');p.write_text(p.read_text()+'''\n/* Modern accessible personnel navigation */
.sidebar{padding:18px 14px;gap:8px;scrollbar-width:thin;scrollbar-color:#6b8b75 transparent}.sidebar .brand{padding-bottom:18px;margin-bottom:8px}.sidebar .navbtn{display:flex;align-items:center;gap:10px;text-align:left;min-height:44px;margin:3px 0;padding:10px 12px;border-radius:10px;transition:background .15s,border-color .15s}.sidebar .navbtn[hidden]{display:none!important}.nav-icon{width:20px;text-align:center;color:#e6c878;font-size:17px;flex:none}.nav-search{margin:0 0 12px}.nav-search input{width:100%;border-radius:9px;background:#ffffff12;border-color:#ffffff35;color:white;padding:10px 12px}.nav-search input::placeholder{color:#c7d8ca}.navlabel{font-size:10px;letter-spacing:1px;margin:12px 0 5px}.topbar{position:sticky;top:0;z-index:5;gap:16px;padding:14px 22px;box-shadow:0 3px 16px #123c2a12}.nav-breadcrumb{font-size:12px;font-weight:650;color:#536a5a}.discord-header-avatar[role=button]{cursor:pointer;border-radius:50%}.discord-header-avatar[role=button]:focus-visible{outline:2px solid #23573d;outline-offset:3px}.discord-profile-heading{padding:8px 0}.discord-profile-heading .discord-avatar{width:96px;height:96px}.phone-tabs button{border-radius:10px;transition:background .15s}.phone-tabs button[aria-current=page]{box-shadow:none}.sidebar .navbtn.active{box-shadow:inset 3px 0 0 #d4af52;background:#2e6648}.card{border-radius:14px}@media(max-width:850px){.nav-breadcrumb{display:none}.sidebar.open{width:min(340px,90vw);padding:16px}.topbar{padding:12px}.phone-tabs{gap:4px}.discord-profile-heading .discord-avatar{width:76px;height:76px}}\n''')
p=Path('static/index.html');p.write_text(p.read_text().replace('/style.css?v=mdpd-green-gold-avatar-3','/style.css?v=modern-nav-4'))

p=Path('static/style.css');p.write_text(p.read_text()+'''
/* Flat, text-first management workspace. */
.sidebar,.sidebar.open{background:#103324;box-shadow:none;border-right:1px solid #294c3a;gap:0;padding:20px 16px;color:#fff}
.sidebar .brand{border-bottom:1px solid #ffffff20;margin-bottom:16px;padding-bottom:16px}
.sidebar .navlabel[hidden],.management-section[hidden],.management-menu [hidden]{display:none!important}
.management-menu{display:flex;flex-direction:column;gap:18px;width:100%;min-width:0}
.management-section{display:flex;flex-direction:column;gap:2px;margin:0;padding:0}
.management-section-label{font-size:11px;font-weight:600;color:#a8c0af;letter-spacing:.045em;text-transform:uppercase;padding:0 10px 5px}
.sidebar .management-menu .navbtn{display:block;width:100%;text-align:left;background:transparent;box-shadow:none;border:1px solid transparent;border-radius:6px;color:#dce8de;font-size:13px;font-weight:500;min-height:38px;padding:9px 10px;margin:0;line-height:1.35}
.sidebar .management-menu .navbtn:hover{background:#204b35;border-color:transparent;color:white}
.sidebar .management-menu .navbtn.active{background:#315a43;color:#fff;border:1px solid #476d55;font-weight:650;box-shadow:none}
.sidebar .nav-search{margin:0}.sidebar .nav-search input{background:#193e2c;border:1px solid #466650;border-radius:6px;color:#fff;font-size:13px;padding:10px}
.sidebar .nav-icon{display:none}.topbar{box-shadow:none;border-bottom:1px solid #d5dfd7}.nav-breadcrumb{font-size:15px;color:#183b29;font-weight:650}
.sidebar .bottom{margin-top:24px;border-top:1px solid #ffffff20;padding-top:14px}
@media(max-width:850px){.sidebar.open{padding:18px 16px;box-shadow:8px 0 24px #0002}.sidebar .management-menu .navbtn{min-height:44px}.phone-tabs{background:#fff;border-top:1px solid #c8d5cb;box-shadow:none;gap:0;padding-left:4px;padding-right:4px}.phone-tabs button{font-size:11px;font-weight:600;min-height:44px;border:0;border-radius:5px;color:#4c6253;background:transparent;white-space:nowrap}.phone-tabs button[aria-current=page]{background:#e5eee7;color:#163c27;box-shadow:none;border:0}.phone-tabs button:hover{background:#e5eee7;color:#163c27}.phone-tabs button span{display:none}.topbar{padding:12px}}
''')
p=Path('static/index.html');p.write_text(p.read_text().replace('/style.css?v=modern-nav-4','/style.css?v=management-nav-5'))

# Preserve the viewport and sidebar position when the application rebuilds its page.
p=Path('static/app.js');s=p.read_text()
s=rep(s,'case \'nav\':page=id;render();return;',"""case 'nav':{
 const y=window.scrollY,x=window.scrollX,side=document.querySelector('.sidebar');
 if(side&&side.clientHeight>0)managementScroll=side.scrollTop;
 page=id;render();
 requestAnimationFrame(()=>{window.scrollTo({top:y,left:x,behavior:'instant'});const nav=document.querySelector('.sidebar');if(nav&&nav.clientHeight>0)nav.scrollTop=managementScroll;});
 return;
}""")
p.write_text(s)
p=Path('static/style.css');p.write_text(p.read_text()+'\nhtml{scroll-behavior:auto}.sidebar{overflow-anchor:none;overscroll-behavior-y:contain}\n')
p=Path('static/index.html');p.write_text(p.read_text().replace('/style.css?v=management-nav-5','/style.css?v=management-nav-6'))

p=Path('static/style.css');p.write_text(p.read_text()+'''
.header-files-button{display:inline-flex;align-items:center;justify-content:center;flex:0 0 40px;width:40px;height:40px;min-width:40px;padding:0;border:1px solid #d5dfd7;border-radius:8px;background:white;color:#23573d;box-shadow:none}
.header-files-button:hover,.header-files-button.active{background:#e5eee7;border-color:#9bb8a4;color:#123c2a}
.header-files-button:focus-visible,.discord-header-avatar:focus-visible{outline:2px solid #23573d;outline-offset:2px}
.discord-header-avatar[aria-current=page]{outline:2px solid #23573d;outline-offset:2px}
@media(max-width:520px){.header-files-button{width:36px;height:36px;min-width:36px;flex-basis:36px}.header-files-button svg{width:19px;height:19px}}
''')
p=Path('static/index.html');p.write_text(p.read_text().replace('/style.css?v=management-nav-6','/style.css?v=header-account-7'))

p=Path('static/style.css');p.write_text(p.read_text()+'''
.profile-cover-card{overflow:hidden}.profile-banner{height:clamp(130px,23vw,240px);background:#17452f;border-radius:9px;overflow:hidden}.profile-banner img{display:block;width:100%;height:100%;object-fit:cover}.profile-banner-meta{display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;font-size:12px;color:var(--muted);padding:12px 0}.profile-banner-meta a{font-weight:600}
''')
p=Path('static/index.html');p.write_text(p.read_text().replace('/style.css?v=header-account-7','/style.css?v=discord-banner-8'))

# Presentation-only rank labels. Never replace canonical rank values in API payloads or form values.
p=Path('static/app.js');s=p.read_text()
import re
# Explicit rank fields used by the existing templates.
s=re.sub(r'\b(esc|tag)\(((?:[A-Za-z_$][\w$]*\.)+(?:rank|author_rank|member_rank|session_rank|proposed_rank|current_rank|old_rank|new_rank|target_rank))\)',r'\1(mdpdRankLabel(\2))',s)
# Concatenated personnel display labels in selection menus.
s=re.sub(r"(\+\s*['\"] (?:·|/|—) ['\"]\s*\+\s*)((?:[A-Za-z_$][\w$]*\.)+rank)\b",r'\1mdpdRankLabel(\2)',s)
p.write_text(s)
p=Path('static/index.html');p.write_text(p.read_text().replace('/app.js?v=discord-banner-exception-15','/app.js?v=discord-rank-labels-16'))
p=Path('static/style.css');p.write_text(p.read_text()+'\n.topbar .tag,.sidebar .tag{white-space:normal;overflow-wrap:anywhere}.discord-avatar-slot{min-width:0;flex-wrap:wrap}\n')
p=Path('static/index.html');p.write_text(p.read_text().replace('/style.css?v=discord-banner-8','/style.css?v=discord-rank-labels-9'))
