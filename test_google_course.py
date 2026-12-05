import os,sqlite3
import google_course as g,coursework as p
os.environ['GOOGLE_CLIENT_ID']='test-client'
os.environ['GOOGLE_CLIENT_SECRET']='test-secret'
c=sqlite3.connect(':memory:');c.row_factory=sqlite3.Row
c.execute('CREATE TABLE users(id INTEGER PRIMARY KEY,active INTEGER,deleted INTEGER,level INTEGER,rank TEXT)')
c.executemany('INSERT INTO users VALUES(?,1,0,?,?)',[(1,2,'Officer'),(2,5,'Captain'),(3,2,'Officer')])
c.execute('CREATE TABLE division_applications(user_id INTEGER,division TEXT,status TEXT)')
c.execute("INSERT INTO division_applications VALUES(1,'k9','Approved')")
c.execute('CREATE TABLE discord_links(user_id INTEGER,discord_id TEXT)')
p.migrate(c);g.migrate(c);g.seed_existing(c,lambda:'2026-12-05');g.seed_existing(c,lambda:'2026-12-05')
assert c.execute('SELECT count(*) FROM course_items').fetchone()[0]==1
item=dict(c.execute('SELECT * FROM course_items').fetchone()); assert item['audience']=='k9,swat' and item['due']=='2026-12-27T04:59:00+00:00'
levels={'Officer':2,'Captain':5}
def user(id,rank,level):return {'id':id,'rank':rank,'level':level,'display_name':rank,'callsign':'Test'}
off=user(1,'Officer',2);cmd=user(2,'Captain',5);other=user(3,'Officer',2)
def rows(c,s,args=()):return [dict(r) for r in c.execute(s,args)]
def one(c,s,args=()):return next(iter(rows(c,s,args)),None)
def req(ok,msg,status=403):
    if not ok:raise ValueError(status,msg)
def deny(fn,status):
    try:fn()
    except ValueError as e:assert e.args[0]==status,e
    else:raise AssertionError('Expected denial')
assert len(p.state(c,off,levels,rows)['items'])==1
assert not p.state(c,other,levels,rows)['items']
assert len(p.state(c,cmd,levels,rows)['items'])==1
assert g.unseal(g.seal('secret'))=='secret'
c.execute('INSERT INTO google_course_links VALUES(?,?,?,?)',(1,'one','one@example.com',''))
c.execute('INSERT INTO google_course_links VALUES(?,?,?,?)',(2,'two','two@example.com',''))
c.execute('INSERT INTO google_course_links VALUES(?,?,?,?)',(3,'three','three@example.com',''))
c.execute('INSERT INTO google_course_owner VALUES(1,?,?)',(g.OWNER,g.seal('test-refresh')))
g.refresh=lambda token:'mock-token'
calls=[]
def mock(url,method='GET',token=None,data=None,**kwargs):
    calls.append((url,method,data))
    if url.endswith('/files?fields=id'):return {'id':'mock-document'}
    if method=='POST' and '/permissions?' in url:return {'id':'mock-permission','role':data['role']}
    if method=='PATCH':return {'id':'mock-permission','role':data['role']}
    return {}
g.request=mock
def run(action,u,d):return g.mutate('course-google-'+action,c,u,d,levels,req,one,rows,lambda d,k:int(d[k]),lambda *a:None,lambda:'2026-12-05')
deny(lambda:run('create',other,{'item_id':item['id']}),403)
deny(lambda:run('create',cmd,{'item_id':item['id']}),403)
r=run('create',off,{'item_id':item['id']});assert 'mock-document' in r['url']
assert any(x[2] and x[2].get('writersCanShare') is False for x in calls)
assert run('create',off,{'item_id':item['id']})==r
deny(lambda:p.mutate('course-submit',c,off,{'item_id':item['id'],'content':'fake','certify':'yes'},levels,req,one,rows,lambda d,k:int(d[k]),lambda *a:None,lambda:'2026-12-05'),400)
deny(lambda:run('submit',off,{'item_id':item['id']}),400)
r=run('submit',off,{'item_id':item['id'],'certify':'yes'})
assert r['complete'] and c.execute('SELECT locked FROM google_course_docs').fetchone()[0]==1
assert any(m=='PATCH' and data=={'role':'reader'} for _,m,data in calls)
rid=int(r['number'].split('-')[1])
deny(lambda:run('review',other,{'id':rid}),403)
assert 'mock-document' in run('review',cmd,{'id':rid})['url']
assert any(m=='POST' and data and data.get('emailAddress')=='two@example.com' and data.get('role')=='writer' for _,m,data in calls)
assert not p.state(c,other,levels,rows)['mine']
print('Managed Google Docs mock tests passed: seed, K9/SWAT audience, permission downgrade, direct submission denial and Captain+ editor access.')
