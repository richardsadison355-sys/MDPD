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
