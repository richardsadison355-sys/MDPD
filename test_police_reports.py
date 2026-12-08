import os,tempfile
from pathlib import Path
with tempfile.TemporaryDirectory() as tmp:
    os.environ['MDPD_DB']=str(Path(tmp)/'report-test.sqlite3')
    os.environ['MDPD_SECURE_COOKIE']='0'
    for k in ('MDPD_CHIEF_PASSWORD','MDPD_CAPTAIN_PASSWORD','MDPD_TEMP_PASSWORD'):
        os.environ[k]='isolated-test-password-not-production'
    import app, police_reports as pr
    app.init()
    h=object.__new__(app.Handler)
    def add(c,name,rank,level):
        i=c.execute('INSERT INTO users(username,password,discord,fivem,rank,callsign,level,must_change,created,display_name) VALUES(?,?,?,?,?,?,?,?,?,?)',(name,'unused',name,name,rank,name,level,0,app.now(),name)).lastrowid
        return app.target(c,i)
    def deny(fn,status):
        try: fn()
        except app.APIError as e: assert e.status==status,(e.status,e.msg)
        else: raise AssertionError('Expected denial')
    def data(kind):
        d={'report_kind':kind,'shift_certify':'yes'}
        for _,fields in pr.TEMPLATES[kind][1]:
            for key,label,*types in fields:
                t=types[0] if types else 'text'
                d[key]=t[0] if isinstance(t,list) else {'yn':'Y','yna':'N/A','date':'2026-12-04','optional-date':'2026-12-04','datetime-local':'2026-12-04T09:30','time':'09:30','number':'0','sign':'forged'}.get(t,'fictional test')
        return d
    with app.db() as c:
        cadet=add(c,'testcadet','Cadet',0); probie=add(c,'testprobie','Probie',1); officer=add(c,'testofficer','Officer',2); other=add(c,'testother','Officer',2); chief=add(c,'testchief','Chief',7)
        assert len(pr.TEMPLATES)==11
        for u in (cadet,probie):
            deny(lambda:h.mutate(c,u,'police-report-create',data('arrest'),{}),403)
            assert 'police_reports' not in h.state(c,u,{'csrf':'test'})
        for kind in pr.TEMPLATES:
            if kind=='supervisor':continue
            result=h.mutate(c,officer,'police-report-create',data(kind),{})
            assert result['report_number'].startswith('RP-')
        deny(lambda:h.mutate(c,officer,'police-report-create',{'report_kind':'arrest'},{}),400)
        bad=data('ois'); bad['bodycam']='invalid'
        deny(lambda:h.mutate(c,officer,'police-report-create',bad,{}),400)
        r=pr.list_reports(c,officer,app.rows)[0]
        deny(lambda:h.mutate(c,other,'police-report-read',{'id':r['id']},{}),404)
        deny(lambda:h.mutate(c,cadet,'police-report-read',{'id':r['id']},{}),403)
        assert len(h.state(c,officer,{'csrf':'test'})['police_reports'])==10
        assert len(h.state(c,other,{'csrf':'test'})['police_reports'])==0
        assert len(h.state(c,chief,{'csrf':'test'})['police_reports'])==10
        deny(lambda:h.mutate(c,officer,'police-report-create',data('supervisor'),{}),403)
        for r in pr.list_reports(c,chief,app.rows):
            read=h.mutate(c,chief,'police-report-read',{'id':r['id']},{})
            for _,fields in pr.TEMPLATES[r['kind']][1]:
                for key,label,*types in fields:
                    if types==['sign']: assert read['fields'][key]!='forged' and 'testofficer' in read['fields'][key]
        result=h.mutate(c,chief,'police-report-create',data('supervisor'),{})
        rid=int(result['report_number'].split('-')[1])
        record=h.mutate(c,chief,'police-report-read',{'id':rid},{})
        assert record['fields']['supervisor_rank']=='Chief' and 'testchief' in record['fields']['signing']
        lt=add(c,'testlt','LT',4); sergeant=add(c,'testsarge','Sergeant',app.ROLE_LEVELS['Sergeant'])
        deny(lambda:h.mutate(c,sergeant,'police-report-create',data('supervisor'),{}),403)
        spoof=dict(sergeant);spoof['level']=7
        deny(lambda:h.mutate(c,spoof,'police-report-create',data('supervisor'),{}),403)
        result=h.mutate(c,lt,'police-report-create',data('supervisor'),{})
        lrid=int(result['report_number'].split('-')[1])
        assert h.mutate(c,lt,'police-report-read',{'id':lrid},{})['fields']['supervisor_rank']=='LT'
        demoted=dict(lt);demoted['rank']='Sergeant';demoted['level']=app.ROLE_LEVELS['Sergeant']
        assert all(r['kind']!='supervisor' for r in h.state(c,demoted,{'csrf':'test'})['police_reports'])
        deny(lambda:h.mutate(c,demoted,'police-report-read',{'id':lrid},{}),404)
        print('Lieutenant+ supervisory creation, Sergeant denial, spoofed-level denial and demoted-account visibility tests passed.')
    with app.db() as c: assert len(pr.list_reports(c,officer,app.rows))==10
    print('Police report tests passed: all ten general templates, required fields, choices, rank access, privacy, command access, verified author, persistence.')
