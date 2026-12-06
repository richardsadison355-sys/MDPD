import division_center as d
def role(i,name,pos):return {'id':str(i),'name':name,'position':pos}
rs=[role(1,'★》Miami-Dade Police Department《★',20),role(2,'—— MDPD Division’s ——',1)]
rs += [role(i+3,v[1],i+2) for i,v in enumerate(d.DIVISIONS.values())]
for i,k in enumerate(d.DIVISIONS):
    assert d.match_roles(rs,[str(i+3)])[0]==[k]
    for form in d.FORMS:
        b=d.pdf(k,form);assert b.startswith(b'%PDF-') and b'/AcroForm' in b
assert d.match_roles(rs,[])[0]==[]
assert d.match_roles(rs,['3','4'])[0]==['k9','air-marine']
assert d.match_roles(rs+[role(100,d.DIVISIONS['k9'][1],10)],['3'])[0]==[]
print('Division permissions and 35 fillable PDF templates passed.')

assert d.match_roles(rs[1:],['3'])[0]==[]
assert d.match_roles(rs[:1]+rs[2:],['3'])[0]==[]
from unittest.mock import patch
class DB:
    def execute(self,*args):return self
    def fetchall(self):return [('k9',)]
    def fetchone(self):return ('123456789012345678',)
person={'id':1,'rank':'Officer','level':2}
with patch.object(d.discord_auth,'member',return_value={'roles':['3'],'user':{}}),patch.object(d.discord_auth,'rank_for',return_value='Officer'),patch.object(d.discord_auth,'role_catalog',return_value=rs):
    assert d.access(DB(),person,{'Officer':2},True)[0]==['k9']
    data=d.state(DB(),person,{'Officer':2})
    html=d.render_center(data)
    assert '/api/division-pdf/k9/application.pdf' in html
    assert '/api/division-pdf/swat/' not in html
with patch.object(d.discord_auth,'member',side_effect=d.discord_auth.DiscordError('unavailable')):
    assert d.access(DB(),person,{'Officer':2},True)==([],[],False)
assert 'No authorized division documents' in d.render_center({'roles':[],'divisions':[],'verified':False})
print('Division page, role boundary and unavailable Discord tests passed.')

# Exercise the real HTML and PDF response handlers, not merely role matching.
from io import BytesIO
levels={'Cadet':0,'Officer':2,'LT':4,'Captain':5,'Police Commander':5,'Deputy Chief':6,'Assistant Chief of Police':6,'Chief':7}
class HTTPError(Exception):
    pass
def require(condition,message,status=400):
    if not condition:raise HTTPError(status,message)
class Response:
    def __init__(self):self.wfile=BytesIO();self.headers={};self.status=None
    def send_response(self,status):self.status=status
    def send_header(self,key,value):self.headers[key]=value
    def end_headers(self):pass
class Unlinked:
    def execute(self,*args):return self
    def fetchall(self):return []
    def fetchone(self):return None
from contextlib import contextmanager
@contextmanager
def command_roles(rank,ids=None):
    with patch.object(d.discord_auth,'member',return_value={'roles':ids if ids is not None else [str(i+3) for i in range(5)],'user':{}}),patch.object(d.discord_auth,'rank_for',return_value=rank),patch.object(d.discord_auth,'role_catalog',return_value=rs):
        yield
for rank in ('Captain','Police Commander','Deputy Chief','Assistant Chief of Police','Chief'):
    command={'id':1,'rank':rank,'level':levels[rank],'active':1}
    assert d.access(Unlinked(),command,levels,True)[0]==[]
    with command_roles(rank):
        assert d.access(DB(),command,levels,True)[0]==list(d.DIVISIONS)
        response=Response()
        d.serve_center(response,DB(),command,levels,require)
        html=response.wfile.getvalue().decode()
        assert response.status==200 and 'COMMAND CLEARANCE' in html
        assert html.count('Fillable PDF template')==35 and html.count('Read-only division reference')==10
        for key in d.DIVISIONS:
            response=Response()
            d.serve(response,DB(),command,levels,'/api/division-pdf/'+key+'/application.pdf',require)
            assert response.status==200 and response.headers['Content-Type']=='application/pdf'
            assert response.wfile.getvalue().startswith(b'%PDF-')
    with command_roles(rank,['5']):
        assert d.access(DB(),command,levels,True)[0]==['swat']
assert d.access(Unlinked(),{'id':1,'rank':'LT','level':4},levels,True)[0]==[]
assert d.access(Unlinked(),{'id':1,'rank':'Officer','level':7},levels,True)[0]==[]
assert d.access(Unlinked(),{'id':1,'rank':'Captain','level':4},levels,True)[0]==[]
assert d.access(Unlinked(),{'id':1,'rank':'Chief','level':7,'must_change':1},levels,True)[0]==[]
assert d.access(Unlinked(),{'id':1,'rank':'Chief','level':7,'active':0},levels,True)[0]==[]
with patch.object(d.discord_auth,'member',return_value={'roles':['3'],'user':{}}),patch.object(d.discord_auth,'rank_for',return_value='Officer'),patch.object(d.discord_auth,'role_catalog',return_value=rs):
    response=Response()
    d.serve(response,DB(),person,levels,'/api/division-pdf/k9/application.pdf',require)
    assert response.status==200
    try:
        d.serve(Response(),DB(),person,levels,'/api/division-pdf/swat/application.pdf',require)
    except HTTPError as exc:assert exc.args[0]==403
    else:raise AssertionError('Unauthorized PDF access')
for path in ('/api/division-pdf/swat/application.pdf','/api/division-pdf/k9/application.pdf'):
    try:d.serve(Response(),None,None,levels,path,require)
    except HTTPError as exc:assert exc.args[0]==401
    else:raise AssertionError('Unauthenticated PDF access')
print('Captain+ command clearance, all five division PDF endpoints, non-command isolation and logged-out denial passed.')

from division_access_docs import DOCUMENTS
with command_roles('Captain'):
    for key in d.DIVISIONS:
        for kind in DOCUMENTS:
            response=Response()
            d.serve(response,DB(),{'id':1,'rank':'Captain','level':5},levels,'/api/division-pdf/'+key+'/'+kind+'.pdf',require)
            assert response.status==200 and response.wfile.getvalue().startswith(b'%PDF-')
print('All ten divisional SOP and rank structure PDF endpoints passed.')

# The directory and division-specific routes must not mix documents.
with command_roles('Captain'):
    for key in d.DIVISIONS:
        response=Response()
        d.serve_detail(response,DB(),{'id':1,'rank':'Captain','level':5},levels,'/api/division-list/'+key,require)
        html=response.wfile.getvalue().decode()
        assert response.status==200 and 'Division List' in html
        assert '/api/division-pdf/'+key+'/division-sop.pdf' in html
        assert '/api/division-pdf/'+key+'/rank-structure.pdf' in html
        assert all('/api/division-pdf/'+other+'/' not in html for other in d.DIVISIONS if other!=key)
with patch.object(d.discord_auth,'member',return_value={'roles':['3'],'user':{}}),patch.object(d.discord_auth,'rank_for',return_value='Officer'),patch.object(d.discord_auth,'role_catalog',return_value=rs):
    d.serve_detail(Response(),DB(),person,levels,'/api/division-list/k9',require)
    try:d.serve_detail(Response(),DB(),person,levels,'/api/division-list/swat',require)
    except HTTPError as exc:assert exc.args[0]==403
    else:raise AssertionError('Unauthorized division detail')
print('Division List and individual division route isolation tests passed.')

# Actual database checks: approved application plus matching Discord role required.
import sqlite3
import division_applications as apps
c=sqlite3.connect(':memory:')
c.execute('CREATE TABLE users(id INTEGER PRIMARY KEY)')
c.executemany('INSERT INTO users VALUES(?)',[(1,),(2,)])
c.execute('CREATE TABLE discord_links(user_id INTEGER,discord_id TEXT)')
apps.migrate(c)
c.execute("INSERT INTO division_applications(user_id,division,applicant,rank,callsign,answers,score,status,created) VALUES(1,'k9','Test','Officer','1L-1','{}',10,'Pending Review','2026-12-05')")
assert d.access(c,person,levels)[0]==[]
try:d.serve(Response(),c,person,levels,'/api/division-pdf/k9/division-sop.pdf',require)
except HTTPError as exc:assert exc.args[0]==403
else:raise AssertionError('Pending applicant accessed PDF')
c.execute("UPDATE division_applications SET status='Approved' WHERE user_id=1")
assert d.access(c,person,levels)[0]==[]
assert d.access(c,{**person,'id':2},levels)[0]==[]
c.execute("INSERT INTO discord_links VALUES(1,'123456789012345678')")
with command_roles('Officer',[]):
    assert d.access(c,person,levels,True)[0]==[]
    try:d.serve(Response(),c,person,levels,'/api/division-pdf/k9/division-sop.pdf',require)
    except HTTPError as exc:assert exc.args[0]==403
    else:raise AssertionError('Missing Discord role allowed PDF access')
with command_roles('Officer',['5']):
    assert d.access(c,person,levels,True)[0]==[]
with command_roles('Officer',['3','5']):
    assert d.access(c,person,levels,True)[0]==['k9']
    d.serve(Response(),c,person,levels,'/api/division-pdf/k9/division-sop.pdf',require)
    try:d.serve(Response(),c,person,levels,'/api/division-pdf/swat/division-sop.pdf',require)
    except HTTPError as exc:assert exc.args[0]==403
    else:raise AssertionError('Cross-division PDF access')
with command_roles('Officer',[]):
    assert d.access(c,person,levels,True)[0]==[]
c.execute("DELETE FROM discord_links")
print('Pending, approved, cross-account and cross-division application gates passed.')

# Recruitment catalog contains all five names but never protected resources.
all_ranks={'Cadet':0,'Probie':1,'Officer':2,'Senior Police Officer':2,'Police Corporal':3,'Sergeant':3,'LT':4,'Captain':5,'Police Commander':5,'Deputy Chief':6,'Assistant Chief of Police':6,'Chief':7}
for rank,level in all_ranks.items():
    u={'id':2,'rank':rank,'level':level}
    result=d.state(c,u,all_ranks)
    assert result['eligible']==(level>=2)
    assert len(result['catalog'])==(5 if level>=2 else 0)
    assert len(result['divisions'])==0
    assert all(set(x)=={'id','name'} for x in result['catalog'])
assert not d.state(c,{'id':2,'rank':'Probie','level':7},all_ranks)['catalog']
assert not d.state(c,{'id':2,'rank':'Officer','level':1},all_ranks)['catalog']
print('All Officer+ ranks have five recruitment tiles without approval or Discord division roles; protected documents remain restricted.')
