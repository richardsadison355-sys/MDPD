import os,json,sqlite3
import discord_auth as d
levels={'Cadet':0,'Officer':2,'Captain':5,'Chief':7}
os.environ['DISCORD_ROLE_MAP']=json.dumps({'123456789012345678':'Officer','123456789012345679':'Captain'})
roles=[{'id':'123456789012345678','name':'Police Officer','managed':False},{'id':'123456789012345679','name':'Captain','managed':False},{'id':'123456789012345680','name':'Chief','managed':True},{'id':'123456789012345681','name':'Cadet','managed':False},{'id':'123456789012345682','name':'Cadet','managed':False},{'id':'123456789012345683','name':'Community Owner','managed':False},{'id':'123456789012345684','name':'@everyone','managed':False}]
d.role_catalog=lambda fresh=False:roles
assert d.rank_for({'roles':['123456789012345678','123456789012345679']},levels)=='Captain'
os.environ['DISCORD_ROLE_MAP']='{}'
assert d.mapping(levels)=={'123456789012345678':'Officer','123456789012345679':'Captain'}
assert d.rank_for({'roles':['123456789012345678']},levels)=='Officer'
assert d.discover_mapping(roles,levels,{'123456789012345680':'Chief'},'123456789012345684').get('123456789012345680') is None
assert d.discover_mapping(roles,levels,{'123456789012345681':'Cadet'},'123456789012345684')['123456789012345681']=='Cadet'
assert d.cap_user({'rank':'Officer','level':2},'Captain',levels)['level']==2
assert d.cap_user({'rank':'Chief','level':7},'Officer',levels)['rank']=='Officer'
assert d.cap_user({'rank':'Captain','level':3},'Captain',levels)['level']==3
assert d.rank_for({'roles':['999999999999999999']},levels)=='Cadet'
assert d.rank_for({'roles':[]},levels)=='Cadet'
assert d.cap_user({'rank':'Chief','level':7},'Cadet',levels)=={'rank':'Cadet','level':0}
c=sqlite3.connect(':memory:');c.execute('CREATE TABLE users(id INTEGER PRIMARY KEY)')
d.migrate(c);d.migrate(c)
assert d.REDIRECT.endswith('/api/discord/callback')
print('Discord tests passed: role-ID mapping, no privilege escalation, minimum Cadet fallback, idempotent migration')

# Distinct flow cookies survive independent simultaneous sign-in attempts.
from urllib.parse import urlparse,parse_qs
from http.cookies import SimpleCookie
s1='A'*43;s2='B'*43
assert d.flow_name(s1)!=d.flow_name(s2)
assert d.flow_matches({'Cookie':d.flow_name(s1)+'='+s1+'; '+d.flow_name(s2)+'='+s2},s1)
assert d.flow_matches({'Cookie':d.flow_name(s1)+'='+s1+'; '+d.flow_name(s2)+'='+s2},s2)
assert not d.flow_matches({'Cookie':d.flow_name(s1)+'='+s2},s1)
assert not d.flow_matches({},s1)
assert not d.flow_matches({},'')
assert '; Path=/; HttpOnly; Secure; SameSite=Lax;' in d.cookie(None,s1,600)
assert d.flow_name(s1)+'=;' in d.cookie(None,'',0,s1)
print('Discord browser state tests passed.')

os.environ['DISCORD_GUILD_ID']='123456789012345684'
assert d.role_name('MDPD | Police Officer')=='police officer'
d.role_catalog=lambda fresh=False:roles+[{'id':'123456789012345685','name':'MDPD | Chief','managed':False}]
d.save_binding(c,'Officer','123456789012345683',levels,'test')
assert d.bindings(c)=={'Officer':'123456789012345683'}
assert d.mapping(levels,c=c).get('123456789012345678') is None
assert d.rank_for({'roles':['123456789012345683']},levels,c)=='Officer'
try:d.save_binding(c,'Captain','123456789012345683',levels,'test')
except d.DiscordError:pass
else:raise AssertionError('Duplicate binding accepted')
d.save_binding(c,'Officer','',levels,'test')
assert not d.bindings(c)
print('Shared role binding tests passed.')

assert d.discover_mapping([{'id':'123456789012345685','name':'MDPD | Captain','managed':False},{'id':'123456789012345679','name':'Captain','managed':False}],levels,{},'123456789012345684')=={'123456789012345679':'Captain'}
try:d.save_binding(c,'Chief','123456789012345685',levels,'test')
except d.DiscordError:pass
else:raise AssertionError('Generated rank must not be bound')
print('Existing server rank preference tests passed.')

assert d.avatar_url({'user':{'id':'123456789012345678','avatar':'a'*32}})=='https://cdn.discordapp.com/avatars/123456789012345678/'+('a'*32)+'.png?size=128'
assert '/avatars/123456789012345678/' in d.avatar_url({'avatar':'b'*32,'user':{'id':'123456789012345678','avatar':'a'*32}})
assert '/guilds/' in d.avatar_url({'avatar':'b'*32,'user':{'id':'123456789012345678'}})
assert '/embed/avatars/' in d.avatar_url({'user':{'id':'123456789012345678','avatar':'https://evil.example/image'}})
assert d.avatar_url({'user':{'id':'invalid'}})==''
print('Discord avatar URL tests passed.')

# Provisioning uses verified IDs and respects discipline, inactive accounts and collisions.
p=sqlite3.connect(':memory:');p.row_factory=sqlite3.Row
p.executescript("""CREATE TABLE users(id INTEGER PRIMARY KEY,username TEXT UNIQUE,password TEXT,discord TEXT,fivem TEXT,rank TEXT,callsign TEXT UNIQUE,level INTEGER,must_change INTEGER,created TEXT,display_name TEXT,must_complete_profile INTEGER,active INTEGER DEFAULT 1,deleted INTEGER DEFAULT 0);CREATE TABLE discipline(id INTEGER PRIMARY KEY,user_id INTEGER,kind TEXT,expires INTEGER);""")
d.migrate(p)
def one(db,sql,args=()):
    r=db.execute(sql,args).fetchone();return dict(r) if r else None
uid='123456789012345690';r1='123456789012345678';r2='123456789012345679'
mp={r1:'Officer',r2:'Captain'}
m={'user':{'id':uid,'username':'test-personnel'},'roles':[r1]}
run=lambda m:d.provision_member(p,m,mp,levels,one,lambda *a:None,lambda:'now',lambda x:'hash')
assert run(m)=='created'
assert run(m)=='unchanged'
u=one(p,'SELECT * FROM users')
assert u['level']==2 and u['must_complete_profile']==1
assert one(p,'SELECT discord_id FROM discord_links')['discord_id']==uid
p.execute('INSERT INTO discipline VALUES(1,?,\'Strike\',?)',(u['id'],int(d.time.time())+600))
m['roles']=[r2]
assert run(m)=='strike_blocked'
assert one(p,'SELECT * FROM users')['level']==2
p.execute('DELETE FROM discipline')
assert run(m)=='updated'
assert one(p,'SELECT * FROM users')['level']==5
p.execute('UPDATE users SET active=0')
assert run(m)=='inactive'
assert run({'user':{'id':'123456789012345691','username':'test-personnel'},'roles':[r1]})=='conflict'
assert run({'user':{'id':'123456789012345692','bot':True},'roles':[r2]})=='skipped'
assert run({'user':{'id':'123456789012345693'},'roles':[]})=='unranked'
print('Automatic Discord provisioning tests passed.')

actual=[["1577444645196136630","MDPD Police Cadet","Cadet"],["1577444645892522137","MDPD Police Officer","Officer"],["1577444646702026752","MDPD Senior Officer","Senior Police Officer"],["1577444647716790524","MDPD Police Corporal","Police Corporal"],["1577444649142853796","MDPD Police Sergeant","Sergeant"],["1577444650510327912","MDPD Police Lieutenant","LT"],["1577444651990777916","MDPD Police Captain","Captain"],["1577444652821516312","MDPD Police Commander","Police Commander"],["1577444653848989866","Deputy Chief of Police","Deputy Chief"],["1577444654666752041","Assistant Chief of Police","Assistant Chief of Police"],["1577444655425912854","Chief of Police","Chief"]]
full_levels={r:i for i,(_,_,r) in enumerate(actual)}
rs=[{'id':rid,'name':'★》'+name+'《★','managed':False} for rid,name,rank in actual]
assert d.discover_mapping(rs,full_levels,{},'1577067731960991847')=={rid:rank for rid,name,rank in actual}
print('Verified decorated ACRP rank names mapping tests passed.')

from PIL import Image
import io,base64
buf=io.BytesIO();Image.new('RGB',(320,180),'green').save(buf,format='PNG')
raw=d.clean_avatar(base64.b64encode(buf.getvalue()).decode())
assert Image.open(io.BytesIO(raw)).size==(256,256)
try:d.clean_avatar('not an image')
except (ValueError,OSError):pass
else:raise AssertionError('Invalid avatar accepted')
print('Profile avatar validation tests passed.')

# Nitro must be explicitly returned by the authenticated OAuth identity endpoint.
saved_bot=d.bot
try:
    d.bot=lambda *args,**kwargs:{'id':uid,'banner':'a_'+'c'*32}
    d.record_profile_meta(p,uid,{'id':uid,'premium_type':2,'banner':'a_'+'c'*32})
    assert d.banner_details(p,uid,one)['banner_animated']
    assert d.banner_details(p,uid,one)['cdn_url'].endswith('.gif?size=1024')
    for premium in (0,1,3,None,True):
        d.record_profile_meta(p,uid,{'id':uid,'premium_type':premium,'banner':'a_'+'c'*32})
        assert not d.banner_details(p,uid,one)['banner_animated']
        assert d.banner_details(p,uid,one)['cdn_url'].endswith('.png?size=1024')
    d.record_profile_meta(p,uid,{'id':uid,'premium_type':2,'banner':'a_'+'c'*32})
    p.execute('UPDATE discord_profile_meta SET verified_at=0 WHERE discord_id=?',(uid,))
    assert not d.banner_details(p,uid,one)['banner_animated']
    assert d.safe_banner('https://evil.example')==''
finally:d.bot=saved_bot
print('Discord banner and Nitro eligibility tests passed.')

# The explicit portal exception permits GIFs only for the named linked Discord identity.
exception_uid='739984191122440334'
saved_bot=d.bot
try:
    d.bot=lambda path,**kwargs:{'id':path.rsplit('/',1)[-1],'banner':'a_'+'d'*32}
    result=d.banner_details(p,exception_uid,one)
    assert result['banner_animated'] and result['banner_animation_exception']
    assert result['nitro_status']=='unverified'
    assert result['cdn_url'].endswith('.gif?size=1024')
    result=d.banner_details(p,'739984191122440335',one)
    assert not result['banner_animated'] and not result['banner_animation_exception']
finally:d.bot=saved_bot
print('Account-specific banner exception tests passed.')

# Existing Discord-created personnel lose elevated access when their rank role is removed.
p.execute('UPDATE users SET active=1 WHERE username=?',('discord-'+uid,))
assert run({'user':{'id':uid,'username':'test-personnel'},'roles':[]})=='updated'
assert one(p,'SELECT rank,level FROM users WHERE username=?',('discord-'+uid,))=={'rank':'Cadet','level':0}
print('Unranked Discord session fallback, rank removal and minimum privilege tests passed.')

# Test migration of the old production OAuth state table and full remembered sign-in.
from unittest.mock import patch
from http.cookies import SimpleCookie
from urllib.parse import urlparse,parse_qs
import time
legacy=sqlite3.connect(':memory:')
legacy.execute('CREATE TABLE users(id INTEGER PRIMARY KEY)')
legacy.execute('CREATE TABLE discord_oauth_states(state TEXT PRIMARY KEY,expires INTEGER NOT NULL,local_user INTEGER,local_session TEXT)')
legacy.execute("INSERT INTO discord_oauth_states VALUES('old',9999999999,NULL,NULL)")
d.migrate(legacy);d.migrate(legacy)
assert legacy.execute("SELECT remember,silent FROM discord_oauth_states WHERE state='old'").fetchone()==(0,0)
p.execute('CREATE TABLE sessions(token TEXT PRIMARY KEY,user_id INTEGER,csrf TEXT,expires INTEGER)')
p.execute('ALTER TABLE users ADD COLUMN onboarding_download INTEGER NOT NULL DEFAULT 0')
p.commit()
class Browser:
    def __init__(self,path,cookies=''):
        self.path=path;self.headers={'Cookie':cookies};self.response=[];self.status=None
    def cookie(self,token):
        return 'mdpd_session='+token+'; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age=43200'
    def send_response(self,status):self.status=status
    def send_header(self,key,value):self.response.append((key,value))
    def end_headers(self):pass
    def location(self):return next(v for k,v in self.response if k=='Location')
    def flow(self):
        q=parse_qs(urlparse(self.location()).query)
        state=q['state'][0]
        cookie=next(v.split(';',1)[0] for k,v in self.response if k=='Set-Cookie' and v.startswith(d.flow_name(state)+'='))
        return state,cookie,q
    def session(self):
        jar=SimpleCookie();jar.load(next(v for k,v in self.response if k=='Set-Cookie' and v.startswith('mdpd_session=')))
        return jar['mdpd_session']
cfg={'CLIENT_ID':'123456789012345678','CLIENT_SECRET':'mock','GUILD_ID':'123456789012345684','BOT_TOKEN':'mock','ROLE_MAP':'{}'}
def mock_request(path,**kwargs):
    if path=='/oauth2/token':return {'access_token':'transient-mock-oauth-token'}
    if path=='/users/@me':return {'id':uid,'username':'test-personnel'}
    raise AssertionError(path)
def callback(browser):
    d.callback(browser,p,levels,one,lambda *a:None,lambda:'now',lambda x:'hash')
with patch.object(d,'ready',return_value=True),patch.object(d,'config',return_value=cfg),patch.object(d,'request',side_effect=mock_request),patch.object(d,'verify_guild'),patch.object(d,'member',return_value={'user':{'id':uid},'roles':[r1]}):
    first=Browser('/api/discord/start?remember=1');d.start(first,p,None,None,False,levels)
    state,flow,q=first.flow()
    assert q['prompt']==['none']
    assert one(p,'SELECT remember,silent FROM discord_oauth_states WHERE state=?',(d.digest(state),))=={'remember':1,'silent':1}
    consent=Browser('/api/discord/callback?state='+state+'&error=consent_required',flow);callback(consent)
    new_state,new_flow,q=consent.flow()
    assert new_state!=state and q['prompt']==['consent']
    assert not one(p,'SELECT state FROM discord_oauth_states WHERE state=?',(d.digest(state),))
    assert one(p,'SELECT remember,silent FROM discord_oauth_states WHERE state=?',(d.digest(new_state),))=={'remember':1,'silent':0}
    # A cancelled interactive prompt must not start another authorization loop.
    cancelled=Browser('/api/discord/callback?state='+new_state+'&error=access_denied',new_flow);callback(cancelled)
    assert cancelled.location()=='/?discord_status=cancelled'
    first=Browser('/api/discord/start?remember=1');d.start(first,p,None,None,False,levels)
    state,flow,q=first.flow()
    before=int(time.time());done=Browser('/api/discord/callback?state='+state+'&code=test-code',flow);callback(done)
    assert done.location()=='/'
    remembered=done.session();assert remembered['max-age']==str(d.REMEMBER_SESSION_SECONDS)
    assert remembered['secure'] and remembered['httponly'] and remembered['samesite']=='Lax' and remembered['path']=='/'
    row=one(p,'SELECT * FROM sessions WHERE token=?',(d.digest(remembered.value),))
    assert before+d.REMEMBER_SESSION_SECONDS<=row['expires']<=int(time.time())+d.REMEMBER_SESSION_SECONDS
    assert row['token']!=remembered.value
    assert one(p,'SELECT discord_id FROM discord_sessions WHERE token=?',(row['token'],))['discord_id']==uid
    current=one(p,'SELECT * FROM users WHERE id=?',(row['user_id'],))
    assert d.verify_session(p,current,dict(row),levels,one)[0]['rank']=='Cadet'
    with patch.object(d,'member',side_effect=d.DiscordError('Membership removed')):
        assert d.verify_session(p,current,dict(row),levels,one)==(None,None)
    assert d.verify_session(p,{**current,'deleted':1},dict(row),levels,one)==(None,None)
    # Unchecked normal sign-in preserves the 12-hour lifetime.
    standard=Browser('/api/discord/start');d.start(standard,p,None,None,False,levels)
    state,flow,q=standard.flow();assert q['prompt']==['consent']
    before=int(time.time());done=Browser('/api/discord/callback?state='+state+'&code=test-code',flow);callback(done)
    assert done.location()=='/'
    assert done.session()['max-age']=='43200'
    assert before+d.STANDARD_SESSION_SECONDS<=one(p,'SELECT expires FROM sessions WHERE token=?',(d.digest(done.session().value),))['expires']<=int(time.time())+d.STANDARD_SESSION_SECONDS
    # Account linking must not opt into an extended session.
    link=Browser('/api/discord/link?remember=1');d.start(link,p,{**current,'must_change':0,'must_complete_profile':0},row,True,levels)
    state,flow,q=link.flow();assert q['prompt']==['consent']
    assert one(p,'SELECT remember,silent FROM discord_oauth_states WHERE state=?',(d.digest(state),))=={'remember':0,'silent':0}
print('Remembered Discord session migration, opt-in cookie and expiry, silent consent fallback, cancellation, membership checks and normal 12-hour login tests passed.')
