import sqlite3
import mdpd_contact as m
c=sqlite3.connect(':memory:');c.row_factory=sqlite3.Row;m.migrate(c);c.commit()
data={'name':'RP Visitor','category':'General inquiry','subject':'Question','message':'How do I apply for the department?','certify':'yes'}
rid,key=m.create(c,data,1000);c.commit()
assert m.lookup(c,'MDPD-TKT-'+str(rid),key)
assert not m.lookup(c,str(rid),'x'*43)
assert c.execute('SELECT key_hash FROM contact_tickets').fetchone()[0]!=key
c.execute("UPDATE contact_tickets SET assignee='123456789012345678',channel='223456789012345678',notice='323456789012345678' WHERE id=?",(rid,))
row=m.lookup(c,str(rid),key);u={'display_name':'Test Commander','rank':'Police Commander'}
msg={'id':'423456789012345678','author':{'id':row['assignee']},'message_reference':{'message_id':row['notice'],'channel_id':row['channel']},'content':'Please visit recruitment.'}
assert not m.accept_reply(c,row,{**msg,'author':{'id':'999999999999999999'}},u,1001)
assert not m.accept_reply(c,row,{**msg,'message_reference':{}},u,1001)
assert m.accept_reply(c,row,msg,u,1001)
assert not m.accept_reply(c,row,msg,u,1001)
assert 'Please visit recruitment.' in m.ticket(c,row,key)
assert 'Support key number' in m.inbox()
assert 'name="reference"' not in m.inbox()
assert len(key)==24 and key.isdigit()
print('Contact ticket private key, verified reply reference and deduplication tests passed.')

assert m.form().count('data-contact-step')==4
assert 'contact-wizard' in m.form() and 'contact-review' in m.form()
assert 'contact-wizard' in m.JS
cmd={**msg,'id':'523456789012345678','content':'-reply Thank you for your inquiry.','message_reference':{}}
assert 'Reply delivered' in m.route_command(c,row,cmd,u,1002)
assert m.route_command(c,row,cmd,u,1002) is None
assert c.execute("SELECT message FROM contact_replies WHERE message_id=?",(cmd['id'],)).fetchone()[0]=='Thank you for your inquiry.'
c.commit()
rid2,key2=m.create(c,data,1003);c.commit()
rid3,key3=m.create(c,data,1003);c.commit()
for tid,notice in [(rid2,'623456789012345678'),(rid3,'723456789012345678')]:
    c.execute("UPDATE contact_tickets SET assignee=?,channel=?,notice=? WHERE id=?",(row['assignee'],row['channel'],notice,tid))
ambiguous={**cmd,'id':'823456789012345678','content':'-reply A private response.'}
assert 'No reply sent' in m.route_command(c,row,ambiguous,u,1004)
assert not c.execute('SELECT 1 FROM contact_replies WHERE message_id=?',(ambiguous['id'],)).fetchone()
explicit={**cmd,'id':'923456789012345678','content':'-reply MDPD-TKT-'+str(rid2)+' Correct ticket.'}
assert 'Reply delivered' in m.route_command(c,row,explicit,u,1004)
assert c.execute('SELECT ticket_id FROM contact_replies WHERE message_id=?',(explicit['id'],)).fetchone()[0]==rid2
print('Four-step ticket wizard, simple Discord command, ambiguity handling and explicit routing checks passed.')

c.commit()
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
# Verify Discord-only Captain+ selection, with inactive linked accounts denied.
c.execute('CREATE TABLE users(id INTEGER PRIMARY KEY,active INTEGER,deleted INTEGER,rank TEXT,level INTEGER)')
c.execute('CREATE TABLE discord_links(user_id INTEGER,discord_id TEXT)')
from unittest.mock import patch
levels={'Cadet':1,'Captain':5,'Chief':6}
uid='123456789012345678'
member={'user':{'id':uid,'username':'Command Test'},'roles':['123456789012345679']}
with patch.object(m.discord_auth,'config',return_value={'GUILD_ID':m.GUILD}),patch.object(m.discord_auth,'member',return_value=member),patch.object(m.discord_auth,'rank_for',return_value='Captain'):
    assert m.command_account(c,uid,levels)['rank']=='Captain'
    c.execute("INSERT INTO users VALUES(1,0,0,'Captain',5)")
    c.execute('INSERT INTO discord_links VALUES(1,?)',(uid,))
    assert m.command_account(c,uid,levels) is None
with patch.object(m.discord_auth,'config',return_value={'GUILD_ID':m.GUILD}),patch.object(m.discord_auth,'member',return_value=member),patch.object(m.discord_auth,'rank_for',return_value='Cadet'):
    assert m.command_account(c,uid,levels) is None
print('Verified Discord Captain+ routing and inactive/low-rank denial checks passed.')

# Mock the Discord REST transport, including full private DM content and a reply.
c.commit()
with patch.object(m.discord_auth,'config',return_value={'GUILD_ID':m.GUILD}),patch.object(m.discord_auth,'member',return_value=member),patch.object(m.discord_auth,'rank_for',return_value='Captain'):
    c.execute('UPDATE users SET active=1 WHERE id=1');c.commit()
    c.execute("UPDATE contact_tickets SET next_attempt=9999999999 WHERE id<>?",(m.lookup(c,'',newkey)['id'],));c.commit()
    newrid=m.lookup(c,'',newkey)['id']
    cid='123456789012345680';bid='123456789012345681';notice='123456789012345682'
    calls=[]
    def bot(path,**kw):
        calls.append((path,kw))
        if path=='/users/@me/channels':return {'id':cid,'type':1,'recipients':[{'id':uid}]}
        if path=='/users/@me':return {'id':bid}
        if path=='/channels/'+cid+'/messages?limit=50':return []
        if path=='/channels/'+cid+'/messages' and kw.get('method')=='POST':return {'id':notice}
        if path=='/channels/'+cid+'/messages?limit=100':return [{'id':'123456789012345683','author':{'id':uid},'content':'-reply We can help.','message_reference':{}}]
        raise AssertionError(path)
    with patch.object(m.discord_auth,'bot',side_effect=bot):
        t=int(m.time.time());m.send_one(db,levels,t)
        delivered=m.lookup(c,'',newkey)
        assert delivered['notice']==notice and delivered['status']=='Delivered'
        dm=next(kw['data'] for path,kw in calls if path=='/channels/'+cid+'/messages')
        assert 'Help' in dm['embeds'][0]['description'] and newkey not in str(dm)
        m.poll_one(db,levels,t+61)
        assert 'We can help.' in m.ticket(c,m.lookup(c,'',newkey),newkey)
print('Mocked complete Discord DM and -reply round trip passed.')
