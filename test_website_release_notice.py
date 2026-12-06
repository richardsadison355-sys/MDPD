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
assert len(sent)==1 and sent[0]['allowed_mentions']=={'parse':[]} and sent[0]['content']==''
desc=sent[0]['embeds'][0]['description']
assert '**01 | Division recruitment**' in desc and '**07 | Release announcements**' in desc
assert '\n\n\u200b\n' in desc and len(desc)<=4096
assert sent[0]['components'][0]['components'][0]['url']==w.PORTAL
os.environ['RAILWAY_GIT_COMMIT_MESSAGE']='Improved portal\n\n- Personnel: Updated the roster display.\n- Navigation: Cleaner menu spacing.'
assert w.deliver(db,{'sha':'b'*40,'deployment':'test2'},1002)
assert len(sent)==2 and sent[1]['allowed_mentions']=={'parse':[]} and sent[1]['content']==''
desc=sent[1]['embeds'][0]['description']
assert '**02 | Personnel**' in desc and '**03 | Navigation**' in desc
assert '\n\n\u200b\n' in desc
assert len(w.payload(r,False)['embeds'][0]['description'])<=4096
assert '@everyone' not in w.safe('@everyone')
print('Website release announcement deduplication and payload tests passed.')

os.environ['RAILWAY_GIT_COMMIT_MESSAGE']='Silent maintenance [skip-discord]'
assert w.silent_release()
os.environ['RAILWAY_GIT_COMMIT_MESSAGE']='Normal release'
assert not w.silent_release()
print('No-mention and silent release tests passed.')
