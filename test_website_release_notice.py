import os,sqlite3
from contextlib import contextmanager
import website_release_notice as w
os.environ['DISCORD_GUILD_ID']='123456789012345678'
r={'sha':'a'*40,'deployment':'test'}
c=sqlite3.connect(':memory:')
@contextmanager
def db():
    with c:yield c
sent=[]
def bot(path,**kw):
    if path=='/channels/'+w.CHANNEL:return {'guild_id':os.environ['DISCORD_GUILD_ID'],'type':0}
    if path.endswith('?limit=50'):return []
    if path=='/users/@me':return {'id':'123456789012345679'}
    sent.append(kw['data']);return {'id':'123456789012345680'}
w.discord_auth.bot=bot
assert w.deliver(db,r,1000)
assert w.deliver(db,r,1001)
assert len(sent)==1 and sent[0]['allowed_mentions']=={'parse':['everyone']}
assert len(sent[0]['embeds'][0]['fields'])==8
assert w.deliver(db,{'sha':'b'*40,'deployment':'test2'},1002)
assert len(sent)==2 and len(sent[1]['embeds'][0]['fields'])==2
print('Website release announcement deduplication and payload tests passed.')
