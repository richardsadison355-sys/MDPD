import sqlite3
from mdpd_recruitment import *
c=sqlite3.connect(':memory:');c.row_factory=sqlite3.Row;migrate(c)
levels={'Officer':2,'Captain':5}
off={'id':1,'rank':'Officer','level':2}
cmd={'id':2,'rank':'Captain','level':5,'display_name':'Captain'}
d={'discord_id':'123456789012345678','discord_name':'Example','rp_name':'Example RP','certify':'yes',**{k:'A thoughtful roleplay response with enough detail to satisfy the question.' for k,_,_ in QUESTIONS}}
assert len(QUESTIONS)==10
assert submit(c,d,10000)==1
try:submit(c,d,10001)
except ValueError:pass
else:raise AssertionError('duplicate pending application')
try:submit(c,{**d,'discord_id':'123456789012345679','motivation':'short'},10001)
except ValueError:pass
else:raise AssertionError('short answer accepted')
def rows(c,s,args):return [dict(r) for r in c.execute(s,args)]
def req(ok,msg,status=403):
    if not ok:raise ValueError(status)
assert state(c,off,levels,rows)=={'command':False,'records':[]}
assert len(state(c,cmd,levels,rows)['records'])==1
args=(c,off,{'id':1,'decision':'Approved','review_note':'Good application','identity_verified':'yes'},levels,req,lambda *a:None,lambda:'2026-12-06',lambda d,k:int(d[k]))
try:review(*args)
except ValueError as e:assert e.args==(403,)
else:raise AssertionError('unauthorized review')
review(args[0],cmd,*args[2:])
assert state(c,cmd,levels,rows)['records'][0]['status']=='Approved'
try:review(args[0],cmd,*args[2:])
except ValueError as e:assert e.args==(409,)
else:raise AssertionError('repeat decision')
assert form().count('<textarea')==10
assert '&lt;script&gt;' in form({'rp_name':'<script>'})
print('Public recruitment validation, duplicate prevention, command privacy and review tests passed.')

from contextlib import contextmanager
from unittest.mock import patch
@contextmanager
def db():
    with c:yield c
assert state(c,cmd,levels,rows)['records'][0]['role_status']=='Queued'
assigned=[]
def fake_member(uid,**kw):
    return {'user':{'id':uid},'roles':list(assigned)}
def fake_bot(path,**kw):
    assert kw['method']=='PUT'
    role=path.rsplit('/',1)[1]
    assert role in APPROVAL_ROLES
    assigned.append(role)
    return {}
catalog=[{'id':r,'permissions':'0','managed':False} for r in APPROVAL_ROLES]
with patch.object(discord_auth,'config',return_value={'GUILD_ID':'1577067731960991847'}),patch.object(discord_auth,'role_catalog',return_value=catalog),patch.object(discord_auth,'member',side_effect=fake_member),patch.object(discord_auth,'bot',side_effect=fake_bot):
    assert process_roles(db,12000)
    assert set(assigned)==set(APPROVAL_ROLES)
    assert not process_roles(db,13000)
assert state(c,cmd,levels,rows)['records'][0]['role_status']=='Assigned'
assert submit(c,{**d,'discord_id':'123456789012345679'},14000)==2
try:review(c,cmd,{'id':2,'decision':'Approved','review_note':'Test'},levels,req,lambda *a:None,lambda:'2026-12-06',lambda d,k:int(d[k]))
except ValueError as e:assert e.args==(400,)
else:raise AssertionError('unverified identity approved')
review(c,cmd,{'id':2,'decision':'Denied','review_note':'Test'},levels,req,lambda *a:None,lambda:'2026-12-06',lambda d,k:int(d[k]))
assert not process_roles(db,15000)
print('Two exact Discord role IDs, verified approval, denial and duplicate-safe assignment tests passed.')
