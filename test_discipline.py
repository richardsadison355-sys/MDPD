"""Build-time isolated tests; never opens the production database."""
import os, tempfile, time
from pathlib import Path
with tempfile.TemporaryDirectory() as tmp:
    os.environ['MDPD_DB']=str(Path(tmp)/'test.sqlite3')
    os.environ['MDPD_SECURE_COOKIE']='0'
    for k in ('MDPD_CHIEF_PASSWORD','MDPD_CAPTAIN_PASSWORD','MDPD_TEMP_PASSWORD'):
        os.environ[k]='isolated-test-password-not-production'
    import app
    app.init()
    assert app.promotion_scope.higher_junior_rank('Cadet','Probie')
    assert app.promotion_scope.higher_junior_rank('Probie','Officer')
    assert app.promotion_scope.higher_junior_rank('Officer','Senior Police Officer')
    assert not app.promotion_scope.higher_junior_rank('Senior Police Officer','Officer')
    assert not app.promotion_scope.higher_junior_rank('Police Corporal','Senior Police Officer')
    h=object.__new__(app.Handler)
    def add(c,name,rank,level):
        i=c.execute('INSERT INTO users(username,password,discord,fivem,rank,callsign,level,must_change,created,display_name) VALUES(?,?,?,?,?,?,?,?,?,?)',(name,'unused',name,name,rank,name,level,0,app.now(),name)).lastrowid
        return app.target(c,i)
    def deny(fn,status):
        try: fn()
        except app.APIError as e: assert e.status==status,(e.status,e.msg)
        else: raise AssertionError('Expected rejection')
    def issue(c,actor,target,kind,reason='Test reason'):
        return h.mutate(c,actor,'discipline-create',{'target_id':target['id'],'kind':kind,'reason':reason},{})
    def promote(c,actor,target):
        return h.mutate(c,actor,'promotion-create',{'target_id':target['id'],'proposed':'Senior Police Officer','reason':'Test promotion'},{})
    with app.db() as c:
        chief=add(c,'testchief','Chief',7)
        captain=add(c,'testcaptain','Captain',5)
        lt=add(c,'testlt','LT',4)
        officer=add(c,'testofficer','Officer',2)
        other=add(c,'testother','Officer',2)
        deny(lambda:issue(c,officer,other,'Strike'),403)
        deny(lambda:issue(c,captain,chief,'Strike'),403)
        deny(lambda:issue(c,captain,officer,'Warning',''),400)
        issue(c,captain,officer,'Warning')
        issue(c,captain,officer,'Write-up')
        assert not app.active_strike(c,officer['id'])
        issue(c,chief,lt,'Strike')
        deny(lambda:promote(c,officer,other),403)
        for forbidden in ('Police Corporal','Sergeant','LT','Captain','Chief','Cadet'):
            deny(lambda:h.mutate(c,lt,'promotion-create',{'target_id':officer['id'],'proposed':forbidden,'reason':'Test forbidden request'},{}),403)
        promote(c,lt,officer) # requester strike must not block target
        pid=app.one(c,'SELECT id FROM promotions WHERE target_id=?',(officer['id'],))['id']
        issue(c,captain,officer,'Strike')
        issue(c,captain,other,'Strike')
        deny(lambda:promote(c,lt,other),409)
        deny(lambda:h.mutate(c,captain,'promotion-review',{'id':pid,'decision':'approve'},{}),409)
        assert app.one(c,'SELECT status FROM promotions WHERE id=?',(pid,))['status']=='Pending'
        mine=h.state(c,officer,{'csrf':'test'})
        assert len(mine['my_discipline'])==3 and mine['my_active_strikes']==1 and 'discipline' not in mine
        assert all(x['user_id']==officer['id'] for x in mine['my_discipline'])
        assert len(h.state(c,captain,{'csrf':'test'})['discipline'])==5
        deny(lambda:h.mutate(c,captain,'account-update',{'id':officer['id'],'username':officer['username'],'discord':officer['discord'],'fivem':officer['fivem'],'rank':'Sergeant','callsign':officer['callsign'],'level':3,'division':'','display_name':officer['display_name'],'active':1},{}),409)
    with app.db() as c:
        assert len(app.discipline_records(c,officer['id']))==3
        assert all(x['expires']-x['issued']==7776000 for x in app.discipline_records(c,officer['id']))
        expired=int(time.time())-1
        c.execute("UPDATE discipline SET issued=?,expires=? WHERE kind='Strike' AND user_id=?",(expired-7776000,expired,officer['id']))
        assert not app.active_strike(c,officer['id'])
        assert len(app.discipline_records(c,officer['id']))==2
        h.mutate(c,captain,'promotion-review',{'id':pid,'decision':'approve'},{})
        assert app.one(c,'SELECT status FROM promotions WHERE id=?',(pid,))['status']=='Approved'
    app.purge_discipline()
    with app.db() as c:
        assert app.one(c,'SELECT count(*) n FROM discipline WHERE user_id=?',(officer['id'],))['n']==2
        assert app.active_strike(c,other['id'])
    with app.db() as c:
        commander=add(c,'testcommander','Commander' if 'Commander' in app.ROLE_LEVELS else 'Police Commander',app.ROLE_LEVELS.get('Commander',app.ROLE_LEVELS.get('Police Commander',5)))
        sid=app.one(c,"SELECT id FROM discipline WHERE user_id=? AND kind='Strike'",(other['id'],))['id']
        payload={'id':sid,'reason':'Command review cleared record','confirm':'yes'}
        deny(lambda:h.mutate(c,captain,'discipline-remove',payload,{}),403)
        deny(lambda:h.mutate(c,officer,'discipline-remove',payload,{}),403)
        deny(lambda:h.mutate(c,commander,'discipline-remove',dict(payload,confirm=''),{}),400)
        assert app.active_strike(c,other['id'])
        h.mutate(c,commander,'discipline-remove',payload,{})
        assert not app.active_strike(c,other['id'])
        assert app.one(c,'SELECT id FROM discipline WHERE id=?',(sid,)) is None
        deny(lambda:h.mutate(c,commander,'discipline-remove',payload,{}),404)
        assert h.state(c,commander,{'csrf':'test'})['discipline_remove_allowed']
        assert not h.state(c,captain,{'csrf':'test'})['discipline_remove_allowed']
    print('Discipline integration tests passed: access, validation, target strike, requester strike, review, direct rank update, privacy, persistence, expiration and purge.')
