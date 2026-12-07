import sqlite3
import mdpd_contact as m
from unittest.mock import patch
c=sqlite3.connect(':memory:');c.row_factory=sqlite3.Row;c.execute('PRAGMA foreign_keys=ON');m.migrate(c);c.commit()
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



# The visitor's existing private support key can send follow-up messages, without Discord.
c.execute("CREATE TABLE users(id INTEGER PRIMARY KEY,username TEXT,display_name TEXT,rank TEXT,active INTEGER,deleted INTEGER)")
c.executemany("INSERT INTO users VALUES(?,?,?,?,1,0)",[(1,'commander','Commander','Police Commander'),(2,'staff','Support Agent','Officer'),(3,'other','Other Agent','Officer'),(4,'captain','Captain','Captain')]);c.commit()
levels={'Officer':2,'Captain':5,'Police Commander':6}
commander={'id':1,'username':'commander','rank':'Police Commander','level':6,'active':1}
staff={'id':2,'username':'staff','display_name':'Support Agent','rank':'Officer','level':2,'active':1}
other={'id':3,'username':'other','rank':'Officer','level':2,'active':1}
captain={'id':4,'username':'captain','rank':'Captain','level':5,'active':1}
def require(ok,message='Denied',code=403):
    if not ok:raise PermissionError(message)
def act(u,a,**data):
    with db() as tc:return m.action(tc,u,data,a,levels,require,lambda *args:None,lambda:'now')
def denied(fn):
    try:fn()
    except PermissionError:return
    raise AssertionError('Unexpected permission grant')
rid=m.lookup(c,'',newkey)['id']
assert not m.state(c,commander,levels)['allowed'] and 'tickets' not in m.state(c,commander,levels)
denied(lambda:act(captain,'support-access',id=2,enabled='yes'))
denied(lambda:act(staff,'support-claim',id=rid))
act(commander,'support-access',id=2,enabled='yes')
act(commander,'support-access',id=3,enabled='yes')
assert m.state(c,staff,levels)['allowed']
assert 'key_hash' not in str(m.state(c,staff,levels)) and newkey not in str(m.state(c,staff,levels))
act(staff,'support-claim',id=rid)
denied(lambda:act(other,'support-claim',id=rid))
denied(lambda:act(other,'support-reply',id=rid,message='Wrong agent'))
act(staff,'support-reply',id=rid,message='We can help.')
with db() as tc:token=m.issue_form_token(tc)
post=Handler({'action':'message','key':newkey,'form_token':token,'message':'Thank you, staff!'})
assert m.public_route(post,'POST',m.PATH,db) and post.status==200 and 'We can help.' in post.wfile.getvalue().decode()
replay=Handler({'action':'message','key':newkey,'form_token':token,'message':'Duplicate'})
assert m.public_route(replay,'POST',m.PATH,db) and replay.status==400
assert [r['origin'] for r in m.state(c,staff,levels)['tickets'][0]['replies']]==['staff','visitor']
# Closing removes exactly the selected ticket, replies and key; other tickets survive.
with db() as tc:rid2,key2=m.create(tc,{**data,'subject':'Other ticket'})
denied(lambda:act(staff,'support-close',id=rid,confirm='no'))
act(commander,'support-access',id=2,enabled='no')
assert not m.support_allowed(c,staff) and m.lookup(c,'',newkey)['staff_account'] is None
denied(lambda:act(staff,'support-reply',id=rid,message='No access'))
act(other,'support-claim',id=rid)
act(other,'support-close',id=rid,confirm='yes')
assert m.lookup(c,'',newkey) is None and m.lookup(c,'',key2)
assert c.execute('SELECT count(*) FROM contact_replies WHERE ticket_id=?',(rid,)).fetchone()[0]==0
assert 'tickets' not in m.state(c,staff,levels)
assert 'restricted Discord support channel' not in m.form()
print('Website-only support access, Commander+ permission, private key, claim isolation, two-way messages, replay prevention, revocation and single-ticket deletion passed.')

# Help Needed is the full open queue, including requests from every public category.
for category in m.CATEGORIES:
    with db() as tc:m.create(tc,{**data,'category':category,'subject':'Queue '+category})
queue=m.state(c,other,levels)['tickets']
assert set(m.CATEGORIES).issubset({r['category'] for r in queue})
assert len(queue)==len(m.CATEGORIES)+1 and rid not in {r['id'] for r in queue}
assert 'tickets' not in m.state(c,captain,levels)
print('Help Needed queue contains every open contact category and excludes closed tickets and unauthorized users.')

# Explicit, selected-only bulk cleanup. No global table deletion.
act(commander,'support-access',id=1,enabled='yes')
ids=[r['id'] for r in queue if r['id']!=rid2][:2]
raw=','.join(map(str,ids))
denied(lambda:act(other,'support-clean',ids=raw,confirm='DELETE'))
denied(lambda:act(commander,'support-clean',ids=raw,confirm='no'))
assert all(c.execute('SELECT 1 FROM contact_tickets WHERE id=?',(i,)).fetchone() for i in ids)
receipt=act(commander,'support-clean',ids=raw+',999999',confirm='DELETE')
assert receipt['deleted_count']==2 and receipt['already_removed']==1 and set(receipt['deleted_ids'])==set(ids)
assert all(r['id'] not in ids for r in receipt['support_desk']['tickets'])
assert act(commander,'support-clean',ids=raw,confirm='DELETE')['deleted_count']==0
assert m.lookup(c,'',key2) and all(not c.execute('SELECT 1 FROM contact_tickets WHERE id=?',(i,)).fetchone() for i in ids)
print('Selected ticket cleanup: Commander+ and Support tag, confirmation, stale selection recovery, and unrelated ticket isolation passed.')

# Direct commander deletion of an unclaimed ticket, without granting ordinary agents extra access.
with db() as tc:direct,keydirect=m.create(tc,{**data,'subject':'Direct delete'})
denied(lambda:act(other,'support-delete',id=direct,confirm='yes'))
denied(lambda:act(other,'support-close',id=direct,confirm='yes'))
denied(lambda:act(commander,'support-delete',id=direct,confirm='no'))
receipt=act(commander,'support-delete',id=direct,confirm='yes')
assert receipt['deleted_count']==1 and not m.lookup(c,'',keydirect) and m.lookup(c,'',key2)
assert act(commander,'support-delete',id=direct,confirm='yes')['already_removed']==1
print('Direct delete, idempotent cleanup, fresh post-delete state and permission checks passed.')

# Reproduce upgraded production databases, not just a fresh install.
with db() as tc:
    tc.execute("""CREATE TABLE contact_staff_dm(
      ticket_id INTEGER NOT NULL REFERENCES contact_tickets(id), uid TEXT NOT NULL,
      channel TEXT NOT NULL DEFAULT '', notice TEXT NOT NULL DEFAULT '', cursor TEXT NOT NULL DEFAULT '',
      next_send INTEGER NOT NULL DEFAULT 0, next_poll INTEGER NOT NULL DEFAULT 0,
      synced TEXT NOT NULL DEFAULT '', next_sync INTEGER NOT NULL DEFAULT 0, PRIMARY KEY(ticket_id,uid))""")
    tc.execute("""CREATE TABLE contact_channel_notices(
      ticket_id INTEGER PRIMARY KEY REFERENCES contact_tickets(id), notice TEXT NOT NULL DEFAULT '',
      next_send INTEGER NOT NULL DEFAULT 0,synced TEXT NOT NULL DEFAULT '',next_sync INTEGER NOT NULL DEFAULT 0,
      channel_id TEXT NOT NULL DEFAULT '',cursor TEXT NOT NULL DEFAULT '',next_poll INTEGER NOT NULL DEFAULT 0)""")
with db() as tc:legacy,keylegacy=m.create(tc,{**data,'subject':'Legacy DM ticket'})
with db() as tc:bulk,keybulk=m.create(tc,{**data,'subject':'Legacy bulk ticket'})
with db() as tc:
    for ticket_id in (legacy,bulk,rid2):
        tc.execute("INSERT INTO contact_staff_dm(ticket_id,uid) VALUES(?,?)",(ticket_id,'legacy-handler'))
        tc.execute("INSERT INTO contact_channel_notices(ticket_id) VALUES(?)",(ticket_id,))
    tc.execute("INSERT INTO contact_replies(message_id,ticket_id,author,message,created) VALUES('legacy-message',?,'Staff','Hello',1)",(legacy,))
assert c.execute('PRAGMA foreign_keys').fetchone()[0]==1
assert act(commander,'support-delete',id=legacy,confirm='yes')['deleted_count']==1
assert act(commander,'support-clean',ids=str(bulk),confirm='DELETE')['deleted_count']==1
for table in ('contact_staff_dm','contact_channel_notices','contact_replies'):
    assert not c.execute('SELECT 1 FROM '+table+' WHERE ticket_id IN (?,?)',(legacy,bulk)).fetchone()
assert not m.lookup(c,'',keylegacy) and not m.lookup(c,'',keybulk) and m.lookup(c,'',key2)
assert c.execute('SELECT count(*) FROM contact_staff_dm WHERE ticket_id=?',(rid2,)).fetchone()[0]==1
assert c.execute('SELECT count(*) FROM contact_channel_notices WHERE ticket_id=?',(rid2,)).fetchone()[0]==1
assert not c.execute('PRAGMA foreign_key_check').fetchall()
# Unexpected constraints must roll back all writes and return a support-specific error.
with db() as tc:
    tc.execute('CREATE TABLE support_test_blocker(ticket_id INTEGER REFERENCES contact_tickets(id))')
    tc.execute('INSERT INTO support_test_blocker VALUES(?)',(rid2,))
with db() as tc:another,keyanother=m.create(tc,{**data,'subject':'Rollback test'})
try:
    act(commander,'support-clean',ids=str(another)+','+str(rid2),confirm='DELETE')
except PermissionError as exc:
    assert 'support request' in str(exc) and 'username' not in str(exc).lower()
else:raise AssertionError('Constraint error was swallowed')
assert m.lookup(c,'',key2) and m.lookup(c,'',keyanother)
assert c.execute('SELECT count(*) FROM contact_staff_dm WHERE ticket_id=?',(rid2,)).fetchone()[0]==1
assert not c.execute('PRAGMA foreign_key_check').fetchall()
print('Legacy Discord DM and channel foreign-key cleanup, selected-ticket isolation, rollback and support-specific error tests passed.')

# Every visitor support page uses a dedicated navy/white stylesheet, independent of recruitment.
import re as _re
for markup in (m.shell(m.form()+m.inbox()),h.wfile.getvalue().decode(),v.wfile.getvalue().decode()):
    assert '<h1>Website Support</h1>' in markup
    style=_re.search(r'<style>(.*?)</style>',markup,_re.S).group(1)
    assert 'background:linear-gradient(115deg,#071729,#173c65)' in style
    assert '.panel{background:#fff' in style and '.contact-steps [aria-current=step]{background:#173e6c;color:#fff' in style
    assert '.ticket-key' in style and '.ticket-reply' in style and '.error' in style
    assert not any(color in style for color in ('#103b2b','#d4af52','#0d3023','#729065','#e6c66d'))
assert 'name="key"' in m.inbox() and m.form().count('data-contact-step')==4
print('Dedicated navy-white support request, key receipt, private inbox and conversation theme checks passed.')
