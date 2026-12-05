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
