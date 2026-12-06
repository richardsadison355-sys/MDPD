import sqlite3
import audit_purge as a
c=sqlite3.connect(':memory:');c.row_factory=sqlite3.Row
c.execute('CREATE TABLE audit_logs(id INTEGER PRIMARY KEY,action TEXT,detail TEXT)')
c.execute('CREATE TABLE personnel(id INTEGER PRIMARY KEY)')
c.execute('INSERT INTO personnel VALUES(1)')
c.executemany('INSERT INTO audit_logs(action,detail) VALUES(?,?)',[('Login','test'),('Updated','test')])
a.migrate(c)
levels={'Officer':2,'Captain':5,'Police Commander':5,'Deputy Chief':6,'Assistant Chief of Police':6,'Chief':7}
def person(rank):return {'id':1,'rank':rank,'level':levels[rank],'display_name':'Test'}
def req(ok,msg,status=403):
    if not ok:raise ValueError(status)
def audit(c,u,act,detail):c.execute('INSERT INTO audit_logs(action,detail) VALUES(?,?)',(act,detail))
def rows(c,s,args=()):return [dict(r) for r in c.execute(s,args)]
def do(u,d):return a.purge(c,u,d,levels,req,audit,lambda:'2026-12-06','audit_logs')
d={'reason':'Routine maintenance','confirmation':'PURGE','certify':'yes'}
for rank in ('Officer','Captain'):
    assert not a.state(c,person(rank),levels,rows,'audit_logs')['allowed']
    try:do(person(rank),d)
    except ValueError as e:assert e.args==(403,)
    else:raise AssertionError('Unauthorized purge')
assert all(a.allowed(person(r),levels) for r in ('Police Commander','Deputy Chief','Assistant Chief of Police','Chief'))
assert not a.allowed({**person('Police Commander'),'level':4},levels)
try:do(person('Police Commander'),{**d,'confirmation':'wrong'})
except ValueError as e:assert e.args==(400,)
else:raise AssertionError('Confirmation bypass')
assert c.execute('SELECT count(*) FROM audit_logs').fetchone()[0]==2
assert do(person('Police Commander'),d)['deleted_count']==2
assert c.execute('SELECT count(*) FROM audit_logs').fetchone()[0]==1
assert c.execute('SELECT count(*) FROM personnel').fetchone()[0]==1
assert a.state(c,person('Chief'),levels,rows,'audit_logs')['history'][0]['deleted_count']==2
assert do(person('Chief'),d)['deleted_count']==1
assert len(a.state(c,person('Chief'),levels,rows,'audit_logs')['history'])==2
print('Commander+ audit maintenance, Captain denial, confirmation, separate purge history and record isolation tests passed.')
