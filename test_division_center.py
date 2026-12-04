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
