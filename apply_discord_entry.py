from pathlib import Path
import re
p=Path('app.py');s=p.read_text()
# Retire the access request mutation paths. Preserve all historical records.
needle="        if a=='audit-purge':"
assert s.count(needle)==1
s=s.replace(needle,"        if a in ('access-request','access-approve','access-deny','request-access','access-reject','request','public-request','public-access-request'):\n            raise APIError('Access requests are retired. Sign in with Discord.',410)\n"+needle)
# Public request handlers precede authenticated mutate; block those routes as well.
needle='        if website_release_notice.marker(self,method,path): return'
assert s.count(needle)==1
s=s.replace(needle,needle+"\n        if method=='POST' and path in ('/api/access-request','/api/request-access','/api/request','/api/public-request','/api/public-access-request','/api/access-approve','/api/access-deny','/api/access-reject'):\n            self.reply({'error':'Access requests are retired. Sign in with Discord.'},410);return")
p.write_text(s)
p=Path('static/app.js');s=p.read_text()
# Remove known navigation/action entries at source, plus handle dynamic markup safely.
s=s.replace("['Administration','Access Requests'","['Administration'").replace("${btn('Access requests','nav','Access Requests')}","")
s=re.sub(r"\s*· Access level: \$\{esc\(S\.user\.level\)\}\s*\(assigned by command\)",'',s)
p.write_text(s+'\n'+Path('discord_entry_ui.js').read_text())
p=Path('static/style.css');p.write_text(p.read_text()+'''
[hidden]{display:none!important}.discord-login{border-top:0;border-bottom:1px solid #56764e;padding:0 0 18px;margin:0 0 18px}.discord-login .discord-button{font-size:16px;padding:15px}.mdpd-main-login-label{font-size:15px;color:#e6c66d;margin:8px 0}
''')
p=Path('static/index.html');s=p.read_text();s=re.sub(r'/app\.js\?v=[^"\x27 ]+','/app.js?v=discord-entry-52',s);s=re.sub(r'/style\.css\?v=[^"\x27 ]+','/style.css?v=discord-entry-52',s);p.write_text(s)
