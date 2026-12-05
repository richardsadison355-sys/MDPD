import sqlite3
from unittest.mock import patch
import division_forms as f
c=sqlite3.connect(':memory:');c.row_factory=sqlite3.Row
c.execute('CREATE TABLE users(id INTEGER PRIMARY KEY)');c.executemany('INSERT INTO users VALUES(?)',[(1,),(2,),(3,)])
f.migrate(c)
levels={'Officer':2,'Captain':5,'LT':4}
off={'id':1,'rank':'Officer','level':2,'display_name':'Owner','callsign':'1L-1'}
other={'id':2,'rank':'Officer','level':2,'display_name':'Other','callsign':'1L-2'}
cmd={'id':3,'rank':'Captain','level':5,'display_name':'Command','callsign':'1L-3'}
def req(ok,msg,status=403):
    if not ok:raise ValueError(status)
def audit(*args):pass
def now():return '2026-12-05'
def rows(c,s,args):return [dict(r) for r in c.execute(s,args)]
def one(c,s,args):return next(iter(rows(c,s,args)),None)
def deny(fn,status):
    try:fn()
    except ValueError as e:assert e.args==(status,)
    else:raise AssertionError('Expected denial')
with patch.object(f,'access',return_value=(['k9'],[],True)):
    for kind in f.BASE:
        d={'division':'k9','form_kind':kind,'certify':'yes','user_id':2,**{k:'2026-12-05' if typ=='date' else 'Example response' for k,l,typ in f.fields('k9',kind)}}
        result=f.submit(c,off,d,levels,req,audit,now);rid=int(result['number'].split('-')[1])
        assert one(c,'SELECT * FROM division_form_records WHERE id=?',(rid,))['user_id']==1
        deny(lambda:f.review(c,other,{'id':rid,'decision':'Approved','review_note':'Test'},levels,req,audit,now,one,lambda d,k:d[k]),403)
        f.review(c,cmd,{'id':rid,'decision':'Approved','review_note':'Test'},levels,req,audit,now,one,lambda d,k:d[k])
    deny(lambda:f.submit(c,off,{**d,'division':'swat'},levels,req,audit,now),403)
    assert len(f.state(c,off,levels,rows)['records'])==6
    assert not f.state(c,other,levels,rows)['records']
    assert not f.state(c,off,levels,rows)['review_queue']
    assert len(f.state(c,cmd,levels,rows)['review_queue'])==6
print('Private division forms, account ownership, cross-division denial and Captain+ review tests passed.')
