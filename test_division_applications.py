import sqlite3
import division_applications as a
c=sqlite3.connect(':memory:');c.row_factory=sqlite3.Row
c.execute('CREATE TABLE users(id INTEGER PRIMARY KEY)');c.executemany('INSERT INTO users VALUES(?)',[(1,),(2,),(3,)])
a.migrate(c)
levels={'Officer':2,'Captain':5,'Cadet':0}
off={'id':1,'rank':'Officer','level':2,'display_name':'Officer Test','callsign':'1L-1'}
cmd={'id':2,'rank':'Captain','level':5,'display_name':'Captain Test','callsign':'1L-2'}
def req(x,m,s=403):
    if not x:raise ValueError(s)
def audit(*args):pass
def now():return '2026-12-05'
def one(c,s,args):
    r=c.execute(s,args).fetchone();return dict(r) if r else None
def rows(c,s,args):return [dict(r) for r in c.execute(s,args)]
for key in a.DIVISIONS:
    d={'division':key,'certify':'yes','quiz_warning':'yes',**{k:'Example detailed response' for k,_ in a.WRITTEN},**{'q_'+k:str(correct) for k,_,_,correct in a.questions(key)}}
    assert len(a.questions(key))==20
    try:a.start(c,off,{**d,'quiz_warning':''},levels,req)
    except ValueError as e:assert e.args==(400,)
    else:raise AssertionError('Quiz warning bypassed')
    res=a.start(c,off,d,levels,req)
    try:a.answer(c,off,{'division':key,'position':0,'choice':'0'},levels,req,audit,now)
    except ValueError as e:assert e.args==(400,)
    else:raise AssertionError('Answer confirmation bypassed')
    for i,(_,_,_,correct) in enumerate(a.questions(key)):
        assert res['position']==i and len(res['question'])==3
        res=a.answer(c,off,{'division':key,'position':i,'choice':str(correct),'answer_confirm':'yes'},levels,req,audit,now)
        if i==0:
            try:a.answer(c,off,{'division':key,'position':0,'choice':'0','answer_confirm':'yes'},levels,req,audit,now)
            except ValueError as e:assert e.args==(409,)
            else:raise AssertionError('Answer replay accepted')
            assert a.start(c,off,{'division':key},levels,req)['position']==1
    rid=int(res['number'].split('-')[1])
    assert res['complete'] and one(c,'SELECT * FROM division_applications WHERE id=?',(rid,))['score']==20
    try:a.review(c,off,{'id':rid,'decision':'Approved','review_note':'Good'},levels,req,audit,now,one,lambda d,k:d[k])
    except ValueError as e:assert e.args==(403,)
    else:raise AssertionError('Unauthorized review')
    a.review(c,cmd,{'id':rid,'decision':'Approved','review_note':'Good'},levels,req,audit,now,one,lambda d,k:d[k])
assert len(a.state(c,off,levels,rows)['records'])==5
assert not a.state(c,{'id':3,'rank':'Officer','level':2},levels,rows)['records']
assert len(a.state(c,cmd,levels,rows)['review_queue'])==5
assert not a.state(c,cmd,levels,rows)['records']
assert not a.state(c,off,levels,rows)['review_queue']
assert all(not t['questions'] for t in a.state(c,off,levels,rows)['templates'])
assert all(len(t['questions'])==20 and all(len(q)==3 for q in t['questions']) for t in a.state(c,cmd,levels,rows)['templates'])
print('Five divisional applications, server grading, command review and applicant privacy tests passed.')

for rank,level in {'Officer':2,'Senior Police Officer':2,'Police Corporal':3,'Sergeant':3,'LT':4}.items():
    rank_levels={**levels,rank:level}
    fresh={'id':3,'rank':rank,'level':level}
    state=a.state(c,fresh,rank_levels,rows)
    assert state['eligible'] and len(state['templates'])==5 and not state['review_queue']
assert not a.state(c,{'id':3,'rank':'Cadet','level':7},levels,rows)['eligible']
print('Officer+ recruitment templates verified for all non-command ranks.')
