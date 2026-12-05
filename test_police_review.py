import os,tempfile
from pathlib import Path
with tempfile.TemporaryDirectory() as tmp:
    os.environ['MDPD_DB']=str(Path(tmp)/'review.sqlite3')
    os.environ['MDPD_SECURE_COOKIE']='0'
    for k in ('MDPD_CHIEF_PASSWORD','MDPD_CAPTAIN_PASSWORD','MDPD_TEMP_PASSWORD'): os.environ[k]='isolated-test-password-not-production'
    import app, police_review as review
    app.init()
    h=object.__new__(app.Handler)
    def add(c,name,rank,level):
        i=c.execute('INSERT INTO users(username,password,discord,fivem,rank,callsign,level,must_change,created,display_name) VALUES(?,?,?,?,?,?,?,?,?,?)',(name,'unused',name,name,rank,name,level,0,app.now(),name)).lastrowid
        return app.target(c,i)
    def deny(fn,status):
        try: fn()
        except app.APIError as e: assert e.status==status,(e.status,e.msg)
        else: raise AssertionError('Expected denial')
    with app.db() as c:
        officer=add(c,'reviewofficer','Officer',2); other=add(c,'reviewother','Officer',2); lt=add(c,'reviewlt','LT',4); captain=add(c,'reviewcaptain','Captain',5); chief=add(c,'reviewchief','Chief',7); mismatched=add(c,'reviewmismatch','Officer',5)
        d={'report_kind':'incident','datetime':'2026-12-04T10:00','units':'test units','incident':'test incident','location':'test location','report':'initial narrative'}
        h.mutate(c,officer,'police-report-create',d,{})
        rid=app.one(c,'SELECT id FROM police_reports WHERE author_id=?',(officer['id'],))['id']
        def read(actor): return h.mutate(c,actor,'police-report-read',{'id':rid},{})
        def change(actor,**kw): return h.mutate(c,actor,'police-report-review',{'id':rid,**kw},{})
        for u in (officer,other,mismatched):
            assert not h.state(c,u,{'csrf':'test'})['police_review_access']
            deny(lambda:change(u,version='0',decision='approve'),403)
        assert h.state(c,captain,{'csrf':'test'})['police_review_queue'][0]['id']==rid
        assert read(captain)['review_status']=='Pending Review'
        deny(lambda:read(other),404)
        deny(lambda:change(captain,version='0',decision='return'),400)
        deny(lambda:change(captain,version='0',decision='return',fix_signed='forge'),400)
        change(captain,version='0',decision='return',fix_report='Expand narrative',review_note='Check facts')
        r=read(officer); assert r['review_status']=='Corrections Required' and r['review_history'][0]['corrections']['report']['note']=='Expand narrative'
        assert app.one(c,"SELECT id FROM messages WHERE recipient_id=? AND subject LIKE '%Corrections Required%'",(officer['id'],))
        deny(lambda:change(chief,version='0',decision='approve'),409)
        deny(lambda:h.mutate(c,other,'police-report-resubmit',{**d,'id':rid,'version':'1'},{}),403)
        deny(lambda:h.mutate(c,officer,'police-report-resubmit',{**d,'id':rid,'version':'1'},{}),403)
        assert h.state(c,lt,{'csrf':'test'})['police_review_access']
        h.mutate(c,captain,'police-report-resubmit',{**d,'id':rid,'version':'1','report':'corrected narrative'},{})
        assert read(captain)['review_status']=='Pending Review'
        deny(lambda:change(captain,version='0',decision='approve'),409)
        change(lt,version='2',decision='approve')
        r=read(officer); assert r['review_status']=='Approved' and r['fields']['report']=='corrected narrative' and len(r['review_history'])==3
        deny(lambda:h.mutate(c,officer,'police-report-resubmit',{**d,'id':rid,'version':'3'},{}),403)
        h.mutate(c,captain,'police-report-create',d,{})
        own=app.one(c,'SELECT id FROM police_reports WHERE author_id=?',(captain['id'],))['id']
        own_record=h.mutate(c,captain,'police-report-read',{'id':own},{})
        assert own_record['review_status']=='Approved' and own_record['review_version']==1
        assert own_record['review_history'][0]['action']=='Auto-approved by rank'
        assert 'Captain' in own_record['review_history'][0]['actor_name']
        deny(lambda:h.mutate(c,captain,'police-report-review',{'id':own,'version':'1','decision':'approve'},{}),403)
        for rank in ('Captain','Police Commander','Deputy Chief','Assistant Chief of Police','Chief'):
            assert review.pr.auto_approval_allowed({'rank':rank,'level':app.ROLE_LEVELS[rank]},app.ROLE_LEVELS)
        for actor in (officer,lt,mismatched):
            result=h.mutate(c,actor,'police-report-create',{**d,'review_status':'Approved','author_rank':'Chief'}, {})
            assert result['review_status']=='Pending Review'
        print('Captain+ automatic approval, audit history and forged-rank denial passed.')
        assert 'initial narrative' in app.one(c,'SELECT snapshot FROM police_report_reviews WHERE report_id=? AND version=1',(rid,))['snapshot']
    app.init()
    with app.db() as c: assert app.one(c,'SELECT review_status FROM police_reports WHERE id=?',(rid,))['review_status']=='Approved'
    print('Review tests passed: permissions, return, field notes, inbox, correction, resubmission, approval, history, stale versions and persistence.')
