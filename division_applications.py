"""ACRP divisional recruitment and server-graded knowledge assessment."""
import json
from division_center import DIVISIONS,command_clearance
COMMON=[["policy","What should you do if a division instruction conflicts with ACRP rules?",["Follow the instruction anyway","Stop and ask Command Staff for clarification","Ignore both rules"],1],["cert","When can you undertake independent division assignments?",["After approval and required certification","Immediately after applying","When a friend gives permission"],0],["records","How should division activity be documented?",["Only if someone complains","With fictional or invented facts","Accurately using required report forms"],2],["strike","What happens when a member receives a disciplinary strike?",["Automatic promotion","Membership may be reviewed by Command Staff","Delete the record"],1],["access","Does passing the application test automatically grant a Discord division role?",["Yes","Only if the score is perfect","No, command approval and role assignment are required"],2]]
SPECIFIC={"k9":[["orientation","Before independent handler work, what must you complete?",["Handler orientation and supervised evaluation","Only vehicle selection","Nothing"],0],["welfare","What should you do when a roleplay scene becomes disruptive?",["Continue regardless","Stop and coordinate with staff","Ignore player concerns"],1],["record","What should a K9 activity record include?",["Only the canine name","No details","Assignment, training and outcome"],2],["asset","Which assets may a handler use?",["Approved roleplay assets","Any downloaded asset","Another member's restricted assets"],0],["issue","Who should receive reports of asset issues?",["Unrelated players","Division leadership","Nobody"],1]],"air-marine":[["crew","What precedes independent aircraft or vessel assignments?",["Approved familiarization and supervised evaluation","A vehicle purchase","No training"],0],["rules","Which rules govern simulated flight and marine scenes?",["Personal preference","Server flight and boating rules","No rules"],1],["mission","What belongs in the mission record?",["Only a screenshot","Nothing","Crew, asset, assignment and outcome"],2],["asset","Which craft may personnel use?",["Approved craft within certification","Any craft","Unrestricted assets"],0],["issue","How should simulated asset faults be handled?",["Hide them","Record and notify leadership","Ignore them"],1]],"swat":[["approval","Who approves planned specialized roleplay events?",["Command","Any participant","No one"],0],["scene","What standards apply during specialized scenes?",["Only personal rules","ACRP rules and player coordination","None"],1],["record","What should a scene review document?",["Just a team name","Nothing","Participants, authorizations and outcomes"],2],["training","What is required before independent assignments?",["Approved orientation and exercises","A uniform only","No preparation"],0],["review","Who leads the post-event review?",["An unrelated player","A designated supervisor","Nobody"],1]],"traffic":[["vehicles","Which vehicles may traffic personnel use?",["Approved vehicles and markings","Any restricted vehicle","Unapproved liveries"],0],["assignment","Who should coordinate traffic assignments?",["Random players","Authorized supervisors","Nobody"],1],["report","What belongs in traffic reports?",["Only a name","No information","Incident reference, involved units and disposition"],2],["rules","What rules apply to traffic scenes?",["ACRP traffic and scene rules","Personal preferences","No rules"],0],["concern","Where should policy concerns be directed?",["Public arguments","Supervisor review","Nowhere"],1]],"fto":[["training","What should instructors use?",["Approved training modules and criteria","Personal arbitrary requirements","No standards"],0],["evaluation","How should trainee performance be documented?",["By guessing","Objective observations and coaching","Only pass or fail without notes"],1],["certification","Who may certify completion?",["Any member","A trainee","Authorized instructors"],2],["record","What belongs in a training record?",["Attendance, module, observations and outcome","Only a callsign","Nothing"],0],["dispute","Who reviews disputed evaluation results?",["Unrelated players","Command Staff","No one"],1]]}
WRITTEN=[['motivation','Why are you applying to this division?'],['experience','Describe your relevant roleplay experience and training.'],['availability','What days and times are you available? Include timezone.'],['professionalism','Describe how you would respond to a disagreement with a supervisor.'],['scenario','Describe how you would handle an assignment outside your certification.'],['development','What skills do you want to improve and how will you contribute?']]
def migrate(c):
    c.execute("""CREATE TABLE IF NOT EXISTS division_applications(
        id INTEGER PRIMARY KEY AUTOINCREMENT,user_id INTEGER NOT NULL REFERENCES users(id),
        division TEXT NOT NULL,applicant TEXT NOT NULL,rank TEXT NOT NULL,callsign TEXT NOT NULL,
        answers TEXT NOT NULL,score INTEGER NOT NULL,status TEXT NOT NULL DEFAULT 'Pending Review',
        created TEXT NOT NULL,reviewer TEXT NOT NULL DEFAULT '',review_note TEXT NOT NULL DEFAULT '',
        reviewed TEXT NOT NULL DEFAULT '')""")
    c.execute("CREATE UNIQUE INDEX IF NOT EXISTS division_application_pending ON division_applications(user_id,division) WHERE status='Pending Review'")
def eligible(u,levels):
    return bool(u and u.get('active',1) and not u.get('must_change') and not u.get('must_complete_profile') and u.get('level',-1)>=2 and levels.get(u.get('rank'),-1)>=2)
def questions(key):return COMMON+SPECIFIC[key]
def state(c,u,levels,rows):
    if not eligible(u,levels):return {'eligible':False,'command':False,'templates':[],'records':[],'review_queue':[]}
    command=command_clearance(u,levels)
    templates=[{'id':k,'name':name,'common':[[q,p,a] for q,p,a,_ in COMMON],'specific':[[q,p,a] for q,p,a,_ in SPECIFIC[k]],'written':WRITTEN} for k,(name,_) in DIVISIONS.items()]
    records=rows(c,'SELECT * FROM division_applications WHERE user_id=? ORDER BY id DESC',(u['id'],))
    queue=rows(c,'SELECT * FROM division_applications ORDER BY id DESC',()) if command else []
    for rec in records+queue:rec['answers']=json.loads(rec['answers'])
    return {'eligible':True,'command':command,'templates':templates,'records':records,'review_queue':queue}
def submit(c,u,d,levels,require,audit,now):
    require(eligible(u,levels),'Officer+ account required.',403)
    key=d.get('division')
    require(isinstance(key,str) and key in DIVISIONS,'Invalid division.',400)
    require(not c.execute("SELECT id FROM division_applications WHERE user_id=? AND division=? AND status IN ('Pending Review','Approved')",(u['id'],key)).fetchone(),'An application is already pending or approved for this division.',409)
    answers={}
    for fid,label in WRITTEN:
        v=d.get(fid,'')
        require(isinstance(v,str) and 10<=len(v.strip())<=3000,'Complete '+label+' (10–3000 characters).',400)
        answers[fid]=v.strip()
    score=0
    for fid,label,options,correct in questions(key):
        v=d.get('q_'+fid)
        require(isinstance(v,str) and v in ('0','1','2'),'Answer every knowledge question.',400)
        answers['q_'+fid]=int(v);score+=int(v)==correct
    require(d.get('certify')=='yes','Confirm the applicant declaration.',400)
    answers['certify']=True
    rid=c.execute('INSERT INTO division_applications(user_id,division,applicant,rank,callsign,answers,score,created) VALUES(?,?,?,?,?,?,?,?)',(u['id'],key,u.get('display_name') or u['fivem'],u['rank'],u['callsign'],json.dumps(answers,ensure_ascii=False),score,now())).lastrowid
    audit(c,u,'Division application submitted','DA-'+str(rid)+' / '+key)
    return {'number':'DA-'+str(rid)}
def review(c,u,d,levels,require,audit,now,one,integer):
    require(command_clearance(u,levels),'Captain+ required.',403)
    rid=integer(d,'id');r=one(c,'SELECT * FROM division_applications WHERE id=?',(rid,))
    require(r and r['status']=='Pending Review','Application not pending.',409)
    require(r['user_id']!=u['id'],'Another command member must review your application.',403)
    decision=d.get('decision');note=d.get('review_note','')
    require(decision in ('Approved','Denied'),'Invalid decision.',400)
    require(isinstance(note,str) and 3<=len(note.strip())<=3000,'Provide review notes.',400)
    require(decision!='Approved' or r['score']>=8,'Minimum knowledge test score is 80%.',409)
    changed=c.execute("UPDATE division_applications SET status=?,reviewer=?,review_note=?,reviewed=? WHERE id=? AND status='Pending Review'",(decision,(u.get('display_name') or u['fivem'])+' / '+u['rank'],note.strip(),now(),rid)).rowcount
    require(changed==1,'Application already reviewed.',409)
    audit(c,u,'Division application '+decision.lower(),'DA-'+str(rid))
    return {'number':'DA-'+str(rid)}
