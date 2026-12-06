import sqlite3,json
from unittest.mock import patch
import personnel_unit as p
c=sqlite3.connect(':memory:');c.row_factory=sqlite3.Row
c.execute('CREATE TABLE users(id INTEGER PRIMARY KEY,display_name TEXT,fivem TEXT,rank TEXT,callsign TEXT,level INTEGER,active INTEGER,deleted INTEGER)')
c.executemany('INSERT INTO users VALUES(?,?,?,?,?,?,1,0)',[(1,'FTO','FTO','Officer','1L-1',2),(2,'Officer','Officer','Officer','1L-2',2),(3,'Captain','Captain','Captain','1L-3',5),(4,'Other','Other','Officer','1L-4',2)])
c.execute('CREATE TABLE discord_links(user_id INTEGER,discord_id TEXT)')
c.execute('CREATE TABLE fto_authorizations(user_id INTEGER)')
c.execute('INSERT INTO fto_authorizations VALUES(1)')
p.migrate(c)
levels={'Officer':2,'Captain':5}
def rows(c,s,args=()):return [dict(r) for r in c.execute(s,args)]
def one(c,s,args=()):return next(iter(rows(c,s,args)),None)
def req(ok,msg,status=403):
    if not ok:raise ValueError(status)
def deny(fn,status):
    try:fn()
    except ValueError as e:assert e.args==(status,)
    else:raise AssertionError('Expected denial')
def audit(*a):pass
def now():return '2026-12-05'
def form(schema):return {'certify':'yes',**{k:'2026-12-05' if t=='date' else '12:00' if t=='time' else 'Test roleplay detail' for k,l,t in schema}}
f,o,cmd,other=[one(c,'SELECT * FROM users WHERE id=?',(i,)) for i in range(1,5)]
integer=lambda d,k:int(d[k])
d={**form(p.RIDE_FIELDS),'target_id':'2'}
deny(lambda:p.create_ride(c,o,d,levels,req,one,integer,audit,now),403)
p.create_ride(c,f,d,levels,req,one,integer,audit,now)
assert len(p.state(c,o,levels,rows)['my_rides'])==1
assert not p.state(c,other,levels,rows)['rides']
uid='123456789012345678'
with patch.object(p.discord_auth,'member',return_value={'user':{'id':uid},'roles':[]}):
    p.create_ride(c,f,{**form(p.RIDE_FIELDS),'discord_id':uid},levels,req,one,integer,audit,now)
assert not p.state(c,other,levels,rows)['my_rides']
c.execute('INSERT INTO discord_links VALUES(4,?)',(uid,))
assert len(p.state(c,other,levels,rows)['my_rides'])==1
p.create_log(c,o,form(p.LOG_FIELDS),req,audit,now)
assert len(p.state(c,o,levels,rows)['logs'])==1
assert not p.state(c,f,levels,rows)['logs'] and not p.state(c,f,levels,rows)['queue']
assert len(p.state(c,cmd,levels,rows)['queue'])==1
d={'id':'1','decision':'Approved','review_note':'Verified'}
deny(lambda:p.review_log(c,f,d,levels,req,one,integer,audit,now),403)
p.review_log(c,cmd,d,levels,req,one,integer,audit,now)
assert p.state(c,o,levels,rows)['logs'][0]['status']=='Approved'
print('Ride-along authorization, linked and later-linked recipient files, activity log privacy and command approval tests passed.')

assert p.state(c,o,levels,rows)['my_rides'][0]['can_sign']
deny(lambda:p.sign_ride(c,f,{'id':'1','certify':'yes'},req,one,integer,audit,now),403)
p.sign_ride(c,o,{'id':'1','certify':'yes'},req,one,integer,audit,now)
assert p.state(c,o,levels,rows)['my_rides'][0]['signature_status']=='Signed'
deny(lambda:p.sign_ride(c,o,{'id':'1','certify':'yes'},req,one,integer,audit,now),409)
p.create_loa(c,o,{'start':'2026-12-10','return_date':'2026-12-15','reason':'Personal leave'},req,audit,now)
assert len(p.state(c,o,levels,rows)['loa'])==1 and not p.state(c,other,levels,rows)['loa']
deny(lambda:p.review_loa(c,f,{'id':'1','decision':'Approved','note':'Approved'},levels,req,one,integer,audit,now),403)
p.review_loa(c,cmd,{'id':'1','decision':'Approved','note':'Approved'},levels,req,one,integer,audit,now)
assert p.state(c,o,levels,rows)['loa'][0]['status']=='Approved'
print('Recipient signature and private LOA approval tests passed.')
