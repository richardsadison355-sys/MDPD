import sqlite3,base64
import coursework as p
c=sqlite3.connect(':memory:');c.row_factory=sqlite3.Row
c.execute('CREATE TABLE users(id INTEGER PRIMARY KEY)')
c.executemany('INSERT INTO users VALUES(?)',[(1,),(2,),(3,)])
p.migrate(c)
levels={'Officer':2,'Captain':5}
off={'id':1,'rank':'Officer','level':2,'display_name':'Officer','callsign':'1L-1'}
cmd={'id':2,'rank':'Captain','level':5,'display_name':'Captain','callsign':'1L-2'}
other={'id':3,'rank':'Officer','level':2,'display_name':'Other','callsign':'1L-3'}
def req(ok,msg,status=403):
    if not ok:raise ValueError(status,msg)
def rows(c,s,args=()):return [dict(r) for r in c.execute(s,args)]
def one(c,s,args=()):return next(iter(rows(c,s,args)),None)
def audit(*a):pass
def now():return '2026-12-05'
def run(action,u,d):return p.mutate('course-'+action,c,u,d,levels,req,one,rows,lambda d,k:int(d[k]),audit,now)
def deny(fn,status):
    try:fn()
    except ValueError as e:assert e.args[0]==status,e
    else:raise AssertionError('Expected denial')
deny(lambda:run('module-create',off,{'title':'Test','description':'Overview'}),403)
m=run('module-create',cmd,{'title':'Test','description':'Overview'})['id']
def create(kind,**extra):return run('item-create',cmd,{'module_id':m,'title':kind,'instructions':'Roleplay study materials','due':'2020-01-01T12:00:00+00:00','kind':kind,'points':100,'publication':'publish',**extra})['id']
q=create('Quiz',questions=[{'prompt':'Policy question','options':['A','B','C','D'],'correct':0},{'prompt':'Second question','options':['A','B','C','D'],'correct':1}])
assert 'questions' not in run('state',off,{})['items'][0]
deny(lambda:run('quiz-start',off,{'item_id':q}),400)
r=run('quiz-start',off,{'item_id':q,'quiz_warning':'yes'});assert r['position']==0 and len(r['question'])==3
deny(lambda:run('quiz-answer',off,{'item_id':q,'position':0,'choice':'0'}),400)
r=run('quiz-answer',off,{'item_id':q,'position':0,'choice':'0','answer_confirm':'yes'});assert r['position']==1
deny(lambda:run('quiz-answer',off,{'item_id':q,'position':0,'choice':'0','answer_confirm':'yes'}),409)
assert run('quiz-start',off,{'item_id':q})['position']==1
r=run('quiz-answer',off,{'item_id':q,'position':1,'choice':'1','answer_confirm':'yes'});assert r['complete'] and r['score']==100
deny(lambda:run('quiz-start',off,{'item_id':q,'quiz_warning':'yes'}),409)
file=create('File upload')
r=run('submit',off,{'item_id':file,'filename':'record.txt','file_data':base64.b64encode(b'hello').decode(),'certify':'yes'});rid=int(r['number'].split('-')[1])
deny(lambda:run('download',other,{'id':rid}),404)
assert base64.b64decode(run('download',cmd,{'id':rid})['data'])==b'hello'
assert len(run('state',off,{})['mine'])==2 and not run('state',off,{})['queue']
assert not run('state',other,{})['mine']
deny(lambda:run('grade',other,{'id':rid,'score':100,'feedback':'Excellent'}),403)
run('grade',cmd,{'id':rid,'score':90,'feedback':'Good work'})
assert run('state',off,{})['mine'][0]['score']==90 and run('state',off,{})['mine'][0]['late']==1
link=create('Google Docs link')
deny(lambda:run('submit',off,{'item_id':link,'content':'https://evil.example/document/d/fake','certify':'yes'}),400)
run('submit',off,{'item_id':link,'content':'https://docs.google.com/document/d/example/edit','certify':'yes'})
web=create('Website link')
deny(lambda:run('submit',off,{'item_id':web,'content':'javascript:alert(1)','certify':'yes'}),400)
run('submit',off,{'item_id':web,'content':'https://example.com/roleplay','certify':'yes'})
txt=create('Text entry');run('submit',off,{'item_id':txt,'content':'Written coursework','certify':'yes'})
print('Course modules, due dates, late status, private submissions, file permissions, links, command grading and forward-only quizzes passed.')

draft=create('Text entry',publication='draft')
assert draft not in [i['id'] for i in run('state',off,{})['items']]
assert draft in [i['id'] for i in run('state',cmd,{})['items']]
deny(lambda:run('publication',off,{'item_id':draft,'publication':'publish'}),403)
deny(lambda:run('submit',off,{'item_id':draft,'content':'Hidden','certify':'yes'}),404)
run('publication',cmd,{'item_id':draft,'publication':'publish'})
assert draft in [i['id'] for i in run('state',off,{})['items']]
run('publication',cmd,{'item_id':draft,'publication':'draft'})
assert draft not in [i['id'] for i in run('state',off,{})['items']]
run('publication',cmd,{'item_id':file,'publication':'draft'})
assert rid not in [i['id'] for i in run('state',off,{})['mine']]
deny(lambda:run('download',off,{'id':rid}),404)
assert base64.b64decode(run('download',cmd,{'id':rid})['data'])==b'hello'
run('publication',cmd,{'item_id':file,'publication':'publish'})
assert rid in [i['id'] for i in run('state',off,{})['mine']]
draft_q=create('Quiz',publication='draft',questions=[{'prompt':'Hidden quiz','options':['A','B','C','D'],'correct':0}])
deny(lambda:run('quiz-start',off,{'item_id':draft_q,'quiz_warning':'yes'}),404)
run('publication',cmd,{'item_id':draft_q,'publication':'publish'})
assert run('quiz-start',off,{'item_id':draft_q,'quiz_warning':'yes'})['position']==0
run('publication',cmd,{'item_id':draft_q,'publication':'draft'})
deny(lambda:run('quiz-answer',off,{'item_id':draft_q,'position':0,'choice':'0','answer_confirm':'yes'}),404)
run('publication',cmd,{'item_id':draft_q,'publication':'publish'})
assert run('quiz-start',off,{'item_id':draft_q})['position']==0
print('Draft publication visibility, direct submission and quiz denial, preserved files and attempts, Captain+ control passed.')
