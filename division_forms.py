"""Private account-owned division forms and command review."""
import json
from division_center import DIVISIONS, FORMS, access, command_clearance
BASE={
'training':[('date','Training date','date'),('instructor','Instructor (roleplay name)','text'),('module','Training module','text'),('outcome','Training outcome / observations','area'),('followup','Follow-up requirements','area')],
'evaluation':[('date','Evaluation date','date'),('evaluator','Evaluator (roleplay name)','text'),('professionalism','Professionalism and communication','area'),('attendance','Documentation and attendance','area'),('improvement','Improvement plan','area')],
'report':[('date','Activity date','date'),('reference','Roleplay incident / shift reference','text'),('summary','Activity summary','area'),('outcome','Outcome','area'),('followup','Follow-up','area')],
'equipment':[('asset','Requested vehicle or equipment','text'),('reason','Reason for request','area'),('training','Training or certification details','area'),('restrictions','Proposed restrictions or conditions','area')],
'handbook':[('version','Handbook version reviewed','text'),('date','Review date','date'),('questions','Questions or clarification needed (enter None if not applicable)','area')],
'sop':[('version','SOP version reviewed','text'),('date','Review date','date'),('questions','Questions or clarification needed (enter None if not applicable)','area')]}
SPECIAL={
'k9':('Handler and canine assignment','Handler certification or welfare considerations'),
'air-marine':('Aircraft / vessel and crew assignment','Crew qualification and mission documentation'),
'swat':('Team assignment / approved roleplay event','Command authorization and roleplay event review'),
'traffic':('Traffic unit assignment / vehicle','Traffic policy and documentation considerations'),
'fto':('Training module / trainee reference','Evaluation criteria and coaching considerations')}
def fields(key,kind):
    return BASE[kind]+[('division_context',SPECIAL[key][0],'text'),('division_notes',SPECIAL[key][1],'area')]
def migrate(c):
    c.execute("""CREATE TABLE IF NOT EXISTS division_form_records(
      id INTEGER PRIMARY KEY AUTOINCREMENT,user_id INTEGER NOT NULL REFERENCES users(id),
      division TEXT NOT NULL,kind TEXT NOT NULL,applicant TEXT NOT NULL,rank TEXT NOT NULL,callsign TEXT NOT NULL,
      answers TEXT NOT NULL,status TEXT NOT NULL DEFAULT 'Pending Review',created TEXT NOT NULL,
      reviewer TEXT NOT NULL DEFAULT '',review_note TEXT NOT NULL DEFAULT '',reviewed TEXT NOT NULL DEFAULT '')""")
    c.execute('CREATE INDEX IF NOT EXISTS division_form_owner ON division_form_records(user_id,id)')
def active(u):
    return bool(u and u.get('active',1) and not u.get('must_change') and not u.get('must_complete_profile'))
def state(c,u,levels,rows,division_state=None):
    if not active(u):return {'command':False,'templates':[],'records':[],'review_queue':[]}
    command=command_clearance(u,levels)
    allowed=[x['id'] for x in division_state['divisions']] if division_state is not None else access(c,u,levels)[0]
    templates=[{'division':k,'name':DIVISIONS[k][0],'kind':kind,'title':FORMS[kind][0],'fields':fields(k,kind)} for k in allowed for kind in BASE]
    records=rows(c,'SELECT * FROM division_form_records WHERE user_id=? ORDER BY id DESC',(u['id'],))
    records=[r for r in records if r['division'] in allowed]
    queue=rows(c,'SELECT * FROM division_form_records ORDER BY id DESC',()) if command else []
    for r in records+queue:r['answers']=json.loads(r['answers'])
    return {'command':command,'templates':templates,'records':records,'review_queue':queue}
def submit(c,u,d,levels,require,audit,now):
    require(active(u),'Active personnel account required.',403)
    key,kind=d.get('division'),d.get('form_kind')
    require(isinstance(key,str) and isinstance(kind,str) and key in DIVISIONS and kind in BASE,'Invalid division form.',400)
    require(key in access(c,u,levels,fresh=True)[0],'Division access restricted.',403)
    from datetime import date
    answers={}
    for fid,label,typ in fields(key,kind):
        val=d.get(fid,'')
        require(isinstance(val,str) and 1<=len(val.strip())<=(3000 if typ=='area' else 300),'Complete '+label,400)
        if typ=='date':
            try:date.fromisoformat(val)
            except ValueError:require(False,'Invalid date.',400)
        answers[fid]=val.strip()
    require(d.get('certify')=='yes','Confirm the declaration.',400)
    answers['certify']=True
    rid=c.execute('INSERT INTO division_form_records(user_id,division,kind,applicant,rank,callsign,answers,created) VALUES(?,?,?,?,?,?,?,?)',(u['id'],key,kind,u.get('display_name') or u['fivem'],u['rank'],u['callsign'],json.dumps(answers,ensure_ascii=False),now())).lastrowid
    audit(c,u,'Division form submitted','DF-'+str(rid))
    return {'number':'DF-'+str(rid)}
def review(c,u,d,levels,require,audit,now,one,integer):
    require(command_clearance(u,levels),'Captain+ required.',403)
    rid=integer(d,'id')
    r=one(c,'SELECT * FROM division_form_records WHERE id=?',(rid,))
    require(r and r['status']=='Pending Review','Form not pending.',409)
    require(r['user_id']!=u['id'],'Another command member must review your own form.',403)
    decision,note=d.get('decision'),d.get('review_note','')
    require(decision in ('Approved','Denied'),'Invalid decision.',400)
    require(isinstance(note,str) and 3<=len(note.strip())<=3000,'Provide review notes.',400)
    changed=c.execute("UPDATE division_form_records SET status=?,reviewer=?,review_note=?,reviewed=? WHERE id=? AND status='Pending Review'",(decision,(u.get('display_name') or u['fivem'])+' / '+u['rank'],note.strip(),now(),rid)).rowcount
    require(changed==1,'Form already reviewed.',409)
    audit(c,u,'Division form '+decision.lower(),'DF-'+str(rid))
    return {'number':'DF-'+str(rid)}
