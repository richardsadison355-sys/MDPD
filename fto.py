"""ACRP fictional roleplay training records; no rank or division changes."""
import json
from datetime import date
import police_reports
AREAS=['Professional conduct','Radio / dispatch','Patrol / authorization','Traffic interaction','Incident response','Documentation']
def command(u,levels):
    return u['level']>=5 and levels.get(u['rank'],-1)>=5
def trainer(c,u,levels):
    return command(u,levels) or (police_reports.allowed(u,levels) and c.execute('SELECT 1 FROM fto_authorizations WHERE user_id=?',(u['id'],)).fetchone() is not None)
def migrate(c):
    c.execute("""CREATE TABLE IF NOT EXISTS fto_authorizations(user_id INTEGER PRIMARY KEY REFERENCES users(id),granted_by INTEGER NOT NULL REFERENCES users(id),created TEXT NOT NULL)""")
    c.execute("""CREATE TABLE IF NOT EXISTS fto_evaluations(id INTEGER PRIMARY KEY AUTOINCREMENT,trainee_id INTEGER NOT NULL REFERENCES users(id),author_id INTEGER NOT NULL REFERENCES users(id),trainee_name TEXT NOT NULL,instructor_name TEXT NOT NULL,session_date TEXT NOT NULL,session_id TEXT NOT NULL,scenario TEXT NOT NULL,scores TEXT NOT NULL,practical INTEGER,knowledge INTEGER,modules INTEGER NOT NULL,critical INTEGER NOT NULL,observations TEXT NOT NULL,corrective TEXT NOT NULL,outcome TEXT NOT NULL,status TEXT NOT NULL DEFAULT 'Pending review',reviewer TEXT,review_note TEXT,reviewed TEXT,acknowledged TEXT,created TEXT NOT NULL)""")
    c.execute('CREATE INDEX IF NOT EXISTS fto_trainee ON fto_evaluations(trainee_id,id)')
def identity(u):
    return (u['display_name'] or u['fivem'])+' / '+u['callsign']+' / '+u['rank']
def state(c,u,levels,rows):
    cmd=command(u,levels); tr=trainer(c,u,levels)
    records=rows(c,'SELECT * FROM fto_evaluations ORDER BY id DESC') if cmd else rows(c,'SELECT * FROM fto_evaluations WHERE trainee_id=? OR author_id=? ORDER BY id DESC',(u['id'],u['id'])) if tr else rows(c,'SELECT * FROM fto_evaluations WHERE trainee_id=? ORDER BY id DESC',(u['id'],))
    for r in records:r['scores']=json.loads(r['scores'])
    people=rows(c,'SELECT id,display_name,fivem,callsign,rank,level FROM users WHERE active=1 ORDER BY callsign') if tr else []
    grants=rows(c,'SELECT user_id FROM fto_authorizations') if cmd else []
    return {'trainer':tr,'command':cmd,'records':records,'people':people,'grants':[r['user_id'] for r in grants]}
def text(d,k,limit,require,optional=False):
    v=d.get(k,'');require(isinstance(v,str) and len(v)<=limit and (optional or bool(v.strip())),'Invalid or missing '+k.replace('_',' ')+'.',400);return v.strip()
def number(d,k,lo,hi,require,optional=False):
    v=d.get(k,'')
    if optional and v=='':return None
    require(isinstance(v,(str,int)) and not isinstance(v,bool) and str(v).isdigit() and lo<=int(v)<=hi,'Invalid '+k+'.',400);return int(v)
def eligible(r):
    return r['outcome']=='Pass' and r['modules']==1 and r['knowledge'] is not None and r['knowledge']>=8 and r['critical']==0
def mutate(a,c,u,d,levels,require,one,integer,audit,now):
    cmd=command(u,levels);tr=trainer(c,u,levels)
    if a=='fto-authorize':
        require(cmd,'Training command only.',403)
        t=one(c,'SELECT * FROM users WHERE id=?',(integer(d,'target_id'),))
        require(t and t['active'] and police_reports.allowed(t,levels),'Select an active Police Officer or higher.',400)
        require(t['id']!=u['id'],'Command already has training access.',400)
        action=d.get('decision');require(action in ('grant','revoke'),'Invalid authorization action.',400)
        if action=='grant':c.execute('INSERT OR REPLACE INTO fto_authorizations VALUES(?,?,?)',(t['id'],u['id'],now()))
        else:c.execute('DELETE FROM fto_authorizations WHERE user_id=?',(t['id'],))
        audit(c,u,'FTO authorization '+action,identity(t));return
    if a=='fto-create':
        require(tr,'Authorized FTO or command only.',403)
        t=one(c,'SELECT * FROM users WHERE id=?',(integer(d,'target_id'),))
        require(t and t['active'] and t['id']!=u['id'],'Select another active trainee.',400)
        sd=text(d,'session_date',10,require)
        try: date.fromisoformat(sd)
        except ValueError:require(False,'Invalid session date.',400)
        session=text(d,'session_id',100,require);scenario=text(d,'scenario',300,require)
        scores=[number(d,'score_'+str(i),0,2,require,True) for i in range(6)]
        require(all(x is None for x in scores) or all(x is not None for x in scores),'Enter all six scores, or leave all unassessed.',400)
        total=None if scores[0] is None else sum(scores)
        knowledge=number(d,'knowledge',0,10,require,True)
        modules=number(d,'modules',0,1,require);critical=number(d,'critical',0,1,require)
        obs=text(d,'observations',5000,require);fix=text(d,'corrective',3000,require,True)
        outcome='Not assessed' if total is None else 'Pass' if total>=10 and min(scores)>0 and not critical else 'Retraining'
        require(outcome!='Retraining' or fix,'Document corrective action for retraining.',400)
        cur=c.execute('INSERT INTO fto_evaluations(trainee_id,author_id,trainee_name,instructor_name,session_date,session_id,scenario,scores,practical,knowledge,modules,critical,observations,corrective,outcome,created) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',(t['id'],u['id'],identity(t),identity(u),sd,session,scenario,json.dumps(scores),total,knowledge,modules,critical,obs,fix,outcome,now()))
        audit(c,u,'FTO evaluation submitted','FTO-'+str(cur.lastrowid));return
    if a in ('fto-review','fto-acknowledge'):
        r=one(c,'SELECT * FROM fto_evaluations WHERE id=?',(integer(d,'id'),))
        require(r,'Evaluation not found.',404)
        if a=='fto-acknowledge':
            require(r['trainee_id']==u['id'],'Only the trainee can acknowledge.',403)
            require(not r['acknowledged'],'Already acknowledged.',409)
            c.execute('UPDATE fto_evaluations SET acknowledged=? WHERE id=?',(now(),r['id']))
            audit(c,u,'FTO evaluation acknowledged','FTO-'+str(r['id']));return
        require(cmd and r['author_id']!=u['id'] and r['trainee_id']!=u['id'],'Independent training command review required.',403)
        require(r['status']=='Pending review','Evaluation already reviewed.',409)
        decision=d.get('decision');require(decision in ('Approved','Retraining required'),'Invalid decision.',400)
        note=text(d,'review_note',3000,require,decision=='Approved')
        require(decision!='Approved' or eligible(r),'Clearance requires all modules, knowledge 8/10+, practical 10/12+, no zero and no critical violation.',400)
        c.execute('UPDATE fto_evaluations SET status=?,reviewer=?,review_note=?,reviewed=? WHERE id=?',(decision,identity(u),note,now(),r['id']))
        audit(c,u,'FTO clearance '+decision,'FTO-'+str(r['id']));return
