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
try:d.rank_for({'roles':['999999999999999999']},levels)
except d.DiscordError:pass
else:raise AssertionError('Unmapped role must not grant access')
c=sqlite3.connect(':memory:');c.execute('CREATE TABLE users(id INTEGER PRIMARY KEY)')
d.migrate(c);d.migrate(c)
assert d.REDIRECT.endswith('/api/discord/callback')
print('Discord tests passed: role-ID mapping, no privilege escalation, fail-closed unmapped role, idempotent migration')
