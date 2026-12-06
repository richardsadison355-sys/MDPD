import sqlite3
import mdpd_contact as m
from unittest.mock import patch
c=sqlite3.connect(':memory:');c.row_factory=sqlite3.Row;m.migrate(c);c.commit()
data={'name':'RP Visitor','category':'General inquiry','subject':'Question','message':'How do I apply for the department?','certify':'yes'}
assert m.form().count('data-contact-step')==4
assert 'Support key number' in m.inbox() and 'name="reference"' not in m.inbox()
# Exercise the actual POST route as a Railway-proxied browser request.
import io
from contextlib import contextmanager
from urllib.parse import urlencode
@contextmanager
def db():
    with c:yield c
class Handler:
    def __init__(self,values,origin=m.PORTAL_ORIGIN):
        body=urlencode(values).encode()
        self.headers={'Origin':origin,'Host':'internal.railway','Content-Type':'application/x-www-form-urlencoded','Content-Length':str(len(body))}
        self.rfile=io.BytesIO(body);self.wfile=io.BytesIO();self.status=None
    def send_response(self,status):self.status=status
    def send_header(self,*args):pass
    def end_headers(self):pass
with db() as tc:token=m.issue_form_token(tc)
h=Handler({'action':'create',**data,'subject':'Hi','message':'Help','form_token':token},'null')
assert m.public_route(h,'POST',m.PATH,db) and h.status==201
body=h.wfile.getvalue().decode()
assert 'Request successfully submitted' in body and 'Copy support key' in body
newkey=__import__('re').search(r'id="ticket-access-key" class="ticket-key" readonly value="([^"]+)"',body).group(1)
assert m.lookup(c,'',newkey)
v=Handler({'action':'view','key':newkey})
assert m.public_route(v,'POST',m.PATH,db) and v.status==200
bad=Handler({'action':'create',**data,'form_token':token},'https://other.example')
assert m.public_route(bad,'POST',m.PATH,db) and bad.status==400
assert not m.lookup(c,'','x'*43)
assert m.form({'name':'<script>','subject':'A','message':'Hi','category':'Recruitment'}).count('&lt;script&gt;')==1
assert len(newkey)==24 and newkey.isdigit()
assert m.lookup(c,'',' '.join(newkey[i:i+6] for i in range(0,24,6)))
print('Proxy-independent form token, numeric support key, key-only lookup and replay rejection tests passed.')


a,b=list(m.SUPPORT_STAFF);levels={}
rid=m.lookup(c,'',newkey)['id'];t=int(m.time.time())
cid='623456789012345680';catid='723456789012345680';gid='123456789012345680';notice='223456789012345680';botid='323456789012345680';messages=[];calls=[];created=[]
private={'id':m.SUPPORT_CHANNEL,'type':0,'guild_id':gid,'permission_overwrites':[{'id':gid,'type':0,'deny':'1024','allow':'0'}]}
def bot(path,**kw):
    calls.append((path,kw))
    if path=='/channels/'+m.SUPPORT_CHANNEL:return private
    if path=='/channels/'+cid:return next(ch for ch in created if ch['id']==cid)
    if path=='/users/@me':return {'id':botid}
    if path=='/guilds/'+gid+'/channels':
        if kw.get('method')=='POST':
            payload=kw['data'];ch={**payload,'id':catid if payload['type']==4 else cid,'guild_id':gid};created.append(ch);return ch
        return created
    if path.startswith('/guilds/'+gid+'/members/'):return {'user':{'id':path.rsplit('/',1)[1]}}
    base='/channels/'+cid+'/messages'
    if path==base+'?limit=100':return list(reversed(messages))
    if path==base and kw.get('method')=='POST':return {'id':notice}
    if path==base+'/'+notice and kw.get('method')=='PATCH':return {'id':notice}
    raise AssertionError(path)
def cmd(uid,mid,content):return {'id':mid,'author':{'id':uid},'content':content}
with patch.object(m.discord_auth,'bot',side_effect=bot):
    assert m.channel_context()==gid and m.authorized(a,gid) and not m.authorized('123456789012345678',gid)
    with patch.dict(private,{'permission_overwrites':[]}):
        try:m.channel_context();raise AssertionError('Public channel allowed')
        except m.discord_auth.DiscordError:pass
    m.send_one(db,levels,t);m.send_one(db,levels,t)
    assert c.execute("SELECT count(*) FROM contact_channel_notices WHERE notice<>''").fetchone()[0]==1
    assert len(created)==2 and created[0]['name']==m.WEBSITE_CATEGORY
    assert created[1]['name']=='support-ticket-'+str(rid).zfill(4) and created[1]['parent_id']==catid
    assert c.execute('SELECT channel_id FROM contact_channel_notices WHERE ticket_id=?',(rid,)).fetchone()[0]==cid
    assert m.ensure_ticket_channel(gid,botid,rid)==cid and len(created)==2
    with patch.dict(created[1],{'permission_overwrites':[]}):
        try:m.ensure_ticket_channel(gid,botid,rid,cid);raise AssertionError('Public ticket allowed')
        except m.discord_auth.DiscordError:pass
    dm=next(kw['data'] for path,kw in calls if path=='/channels/'+cid+'/messages')
    assert 'Help' in dm['embeds'][0]['description'] and newkey not in str(dm)
    assert not any('/users/@me/channels' in path for path,kw in calls)
    with db() as tc:
        assert m.route_command(tc,a,m.SUPPORT_CHANNEL,cmd(a,'423456789012345679','-claim ticket '+m.label(rid)),t) is not None
        assert m.lookup(tc,'',newkey)['status']=='Delivered'
    messages.append(cmd(a,'423456789012345680','-claim ticket'))
    m.poll_one(db,levels,t+10)
    assert m.lookup(c,'',newkey)['assignee']==a and m.lookup(c,'',newkey)['status']=='Claimed'
    m.sync_one(db,t+11)
    assert any('Claimed by A. Richards' in str(kw.get('data')) for path,kw in calls if kw.get('method')=='PATCH')
    with db() as tc:
        tc.execute('BEGIN IMMEDIATE')
        assert 'claimed by A. Richards' in m.route_command(tc,b,cid,cmd(b,'523456789012345680','-claim ticket '+m.label(rid)),t+12)
        assert 'Only the claiming' in m.route_command(tc,b,cid,cmd(b,'523456789012345681','-reply '+m.label(rid)+' Wrong recipient'),t+12)
        assert 'Reply delivered' in m.route_command(tc,a,cid,cmd(a,'523456789012345682','-reply We can help.'),t+12)
        assert m.route_command(tc,a,cid,cmd(a,'523456789012345682','-reply We can help.'),t+12) is None
        assert 'closed' in m.route_command(tc,a,cid,cmd(a,'523456789012345683','-close'),t+12)
        assert 'already closed' in m.route_command(tc,a,cid,cmd(a,'523456789012345684','-reply '+m.label(rid)+' Late message'),t+12)
    row=m.lookup(c,'',newkey)
    assert row['status']=='Closed' and 'We can help.' in m.ticket(c,row,newkey)
    assert c.execute('SELECT count(*) FROM contact_replies').fetchone()[0]==1
    m.sync_one(db,t+80)
    assert any('Closed by A. Richards' in str(kw.get('data')) for path,kw in calls if kw.get('method')=='PATCH')
print('Private support channel, single notification, claim/reply/close ownership, duplicate protection and public channel refusal passed.')
# Verify maximum size across submission, storage, display and Discord.
assert 'maxlength="3000"' in m.form() and ' / 3000 characters' in m.JS
with db() as tc:long_token=m.issue_form_token(tc)
long_message='A'*3000
long_post=Handler({'action':'create',**data,'message':long_message,'form_token':long_token},'null')
assert m.public_route(long_post,'POST',m.PATH,db) and long_post.status==201
long_key=__import__('re').search(r'id="ticket-access-key" class="ticket-key" readonly value="([^"]+)"',long_post.wfile.getvalue().decode()).group(1)
long_row=m.lookup(c,'',long_key)
assert long_row['message']==long_message and long_message in m.ticket(c,long_row,long_key)
assert long_message in m.embed(long_row,a)['description'] and len(m.embed(long_row,a)['description'])<=4096
with db() as tc:too_long_token=m.issue_form_token(tc)
too_long=Handler({'action':'create',**data,'message':'B'*3001,'form_token':too_long_token},'null')
assert m.public_route(too_long,'POST',m.PATH,db) and too_long.status==400
print('3000-character support message accepted, preserved in Discord embed and inbox; 3001 rejected.')
