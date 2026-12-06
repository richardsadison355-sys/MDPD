"""Private fictional roleplay personnel activity logs and ride-along records."""
import json,time
from datetime import date,datetime
import fto,discord_auth
from division_center import command_clearance

RIDE_FIELDS=[('session_date','Session date','date'),('start','Start time','time'),('end','End time','time'),('timezone','Time zone','text'),('location','Meeting location / patrol area','text'),('unit','Assigned unit / vehicle','text'),('objectives','Training objectives','area'),('activities','Activities and scenarios','area'),('observations','Performance observations','area'),('coaching','Coaching and follow-up','area'),('outcome','Session outcome','text')]
LOG_FIELDS=[('session_date','Activity date','date'),('start','Shift start','time'),('end','Shift end','time'),('timezone','Time zone','text'),('unit','Unit / assignment','text'),('area','Patrol area','text'),('references','Fictional incident / CAD references','area'),('summary','Activity summary','area'),('outcome','Outcomes and follow-up','area')]
def migrate(c):
    c.execute("""CREATE TABLE IF NOT EXISTS personnel_rides(id INTEGER PRIMARY KEY AUTOINCREMENT,author_id INTEGER NOT NULL REFERENCES users(id),author_name TEXT NOT NULL,target_id INTEGER REFERENCES users(id),discord_id TEXT NOT NULL DEFAULT '',recipient TEXT NOT NULL,details TEXT NOT NULL,created TEXT NOT NULL,dm_status TEXT NOT NULL DEFAULT 'Not requested',next_attempt INTEGER NOT NULL DEFAULT 0)""")
    c.execute("""CREATE TABLE IF NOT EXISTS personnel_activity_logs(id INTEGER PRIMARY KEY AUTOINCREMENT,user_id INTEGER NOT NULL REFERENCES users(id),author_name TEXT NOT NULL,details TEXT NOT NULL,created TEXT NOT NULL,status TEXT NOT NULL DEFAULT 'Pending Review',reviewer TEXT NOT NULL DEFAULT '',review_note TEXT NOT NULL DEFAULT '',reviewed TEXT NOT NULL DEFAULT '')""")
    cols={r[1] for r in c.execute('PRAGMA table_info(personnel_rides)')}
    for k in ('signed_by','signed_at'):
        if k not in cols:c.execute("ALTER TABLE personnel_rides ADD COLUMN "+k+" TEXT NOT NULL DEFAULT ''")
    if 'signature_status' not in cols:c.execute("ALTER TABLE personnel_rides ADD COLUMN signature_status TEXT NOT NULL DEFAULT 'Legacy record'")
    c.execute("""CREATE TABLE IF NOT EXISTS personnel_loa(id INTEGER PRIMARY KEY,user_id INTEGER NOT NULL REFERENCES users(id),author TEXT NOT NULL,start TEXT NOT NULL,return_date TEXT NOT NULL,reason TEXT NOT NULL,status TEXT NOT NULL DEFAULT 'Pending',created TEXT NOT NULL,reviewer TEXT NOT NULL DEFAULT '',note TEXT NOT NULL DEFAULT '',reviewed TEXT NOT NULL DEFAULT '')""")
    c.execute("""CREATE TABLE IF NOT EXISTS personnel_manual_loa(
        id INTEGER PRIMARY KEY AUTOINCREMENT,user_id INTEGER REFERENCES users(id),discord_id TEXT NOT NULL DEFAULT '',
        author TEXT NOT NULL,start TEXT NOT NULL,return_date TEXT NOT NULL,reason TEXT NOT NULL,
        leave_type TEXT NOT NULL,contact_plan TEXT NOT NULL DEFAULT '',return_plan TEXT NOT NULL DEFAULT '',
        status TEXT NOT NULL DEFAULT 'Approved',created TEXT NOT NULL,reviewer TEXT NOT NULL,note TEXT NOT NULL,reviewed TEXT NOT NULL,
        CHECK(user_id IS NOT NULL OR discord_id<>''))""")
    c.execute('CREATE INDEX IF NOT EXISTS manual_loa_recipient ON personnel_manual_loa(user_id,discord_id)')
    c.execute('CREATE INDEX IF NOT EXISTS personnel_rides_recipient ON personnel_rides(target_id,discord_id)')
    c.execute('CREATE INDEX IF NOT EXISTS personnel_activity_owner ON personnel_activity_logs(user_id,id)')
def active(u):
    return bool(u and u.get('active',1) and not u.get('must_change') and not u.get('must_complete_profile'))
def trainer(c,u,levels):
    return active(u) and fto.trainer(c,u,levels)
def identity(u):
    return (u.get('display_name') or u['fivem'])+' / '+u['rank']+' / '+u['callsign']
def fields(d,schema,require):
    out={}
    for key,label,typ in schema:
        v=d.get(key,'')
        require(isinstance(v,str) and 1<=len(v.strip())<=(3000 if typ=='area' else 300),'Complete '+label,400)
        try:
            if typ=='date':date.fromisoformat(v)
            if typ=='time':datetime.strptime(v,'%H:%M')
        except ValueError:require(False,'Invalid '+label,400)
        out[key]=v.strip()
    require(d.get('certify')=='yes','Confirm the declaration.',400)
    return out
def state(c,u,levels,rows):
    if not active(u):return {'trainer':False,'command':False,'rides':[],'my_rides':[],'logs':[],'queue':[],'people':[]}
    tr=trainer(c,u,levels);cmd=command_clearance(u,levels)
    link=c.execute('SELECT discord_id FROM discord_links WHERE user_id=?',(u['id'],)).fetchone()
    uid=link[0] if link else ''
    my=rows(c,"SELECT * FROM personnel_rides WHERE target_id=? OR (target_id IS NULL AND discord_id<>'' AND discord_id=?) ORDER BY id DESC",(u['id'],uid))
    rides=rows(c,'SELECT * FROM personnel_rides ORDER BY id DESC') if cmd else rows(c,"SELECT * FROM personnel_rides WHERE author_id=? OR target_id=? OR (target_id IS NULL AND discord_id<>'' AND discord_id=?) ORDER BY id DESC",(u['id'],u['id'],uid)) if tr else my
    logs=rows(c,'SELECT * FROM personnel_activity_logs WHERE user_id=? ORDER BY id DESC',(u['id'],))
    queue=rows(c,'SELECT * FROM personnel_activity_logs ORDER BY id DESC') if cmd else []
    # Make copies before decoding: non-trainers may share the same records.
    def unpack(rs):return [{**r,'details':json.loads(r['details']),'can_sign':bool(r.get('signature_status')=='Pending Signature' and r.get('author_id')!=u['id'] and ((r.get('target_id')==u['id'] and (not r.get('discord_id') or uid==r.get('discord_id'))) or (r.get('target_id') is None and uid and uid==r.get('discord_id'))))} for r in rs]
    people=rows(c,'SELECT id,display_name,fivem,rank,callsign FROM users WHERE active=1 AND deleted=0 AND id<>? ORDER BY callsign',(u['id'],)) if tr else []
    manual_mine=rows(c,"SELECT *, 'Manual' AS source FROM personnel_manual_loa WHERE user_id=? OR (user_id IS NULL AND discord_id<>'' AND discord_id=?) ORDER BY id DESC",(u['id'],uid))
    manual_queue=rows(c,"SELECT *, 'Manual' AS source FROM personnel_manual_loa ORDER BY id DESC") if cmd else []
    loa_people=rows(c,'SELECT id,display_name,fivem,rank,callsign FROM users WHERE active=1 AND deleted=0 AND id<>? ORDER BY callsign',(u['id'],)) if cmd else []
    return {'trainer':tr,'command':cmd,'rides':unpack(rides),'my_rides':unpack(my),'logs':unpack(logs),'queue':unpack(queue),'people':people,'loa':sorted(rows(c,'SELECT * FROM personnel_loa WHERE user_id=? ORDER BY id DESC',(u['id'],))+manual_mine,key=lambda r:(r['created'],r['id']),reverse=True),'loa_queue':sorted(rows(c,'SELECT * FROM personnel_loa ORDER BY id DESC')+manual_queue,key=lambda r:(r['created'],r['id']),reverse=True) if cmd else [],'loa_people':loa_people}
def create_ride(c,u,d,levels,require,one,integer,audit,now):
    require(trainer(c,u,levels),'Authorized FTO or Captain+ required.',403)
    detail=fields(d,RIDE_FIELDS,require)
    target=d.get('target_id','');uid=d.get('discord_id','')
    require(isinstance(uid,str) and (not uid.strip() or discord_auth.snow(uid.strip())),'Enter a valid Discord user ID.',400);uid=uid.strip()
    require(bool(target) or bool(uid),'Select an officer account or enter a Discord ID.',400)
    t=None
    if target:
        t=one(c,'SELECT * FROM users WHERE id=? AND active=1 AND deleted=0',(integer(d,'target_id'),))
        require(t and t['id']!=u['id'],'Select another active officer.',400)
        linked=c.execute('SELECT discord_id FROM discord_links WHERE user_id=?',(t['id'],)).fetchone()
        require(not uid or (linked and linked[0]==uid),'Discord ID must match the selected verified account. For an unlinked recipient, use Discord ID only.',400)
        uid=linked[0] if linked else ''
    else:
        require(discord_auth.snow(uid),'Discord ID required.',400)
        t=one(c,'SELECT u.* FROM users u JOIN discord_links l ON l.user_id=u.id WHERE l.discord_id=? AND u.active=1 AND u.deleted=0',(uid,))
        require(not t or t['id']!=u['id'],'Cannot create a ride-along for yourself.',400)
    if uid:
        try:member=discord_auth.member(uid,fresh=True)
        except discord_auth.DiscordError:require(False,'Discord recipient could not be verified in the ACRP server.',400)
        require(not member.get('user',{}).get('bot'),'Choose a human server member.',400)
        require(not c.execute('SELECT 1 FROM discord_links WHERE user_id=? AND discord_id=?',(u['id'],uid)).fetchone(),'Cannot create a ride-along for yourself.',400)
    recipient=identity(t) if t else ('Discord member '+uid)
    rid=c.execute('INSERT INTO personnel_rides(author_id,author_name,target_id,discord_id,recipient,details,created,dm_status,signature_status) VALUES(?,?,?,?,?,?,?,?,?)',(u['id'],identity(u),t['id'] if t else None,uid,recipient,json.dumps(detail,ensure_ascii=False),now(),'Queued' if uid else 'No linked Discord ID','Pending Signature')).lastrowid
    audit(c,u,'Ride-along created','RA-'+str(rid));return {'number':'RA-'+str(rid)}
def sign_ride(c,u,d,require,one,integer,audit,now):
    require(active(u),'Active personnel required.',403)
    r=one(c,'SELECT * FROM personnel_rides WHERE id=?',(integer(d,'id'),))
    link=c.execute('SELECT discord_id FROM discord_links WHERE user_id=?',(u['id'],)).fetchone()
    require(r and r['author_id']!=u['id'] and (r['target_id']==u['id'] or (r['target_id'] is None and link and link[0]==r['discord_id'])),'Only the recipient may sign.',403)
    require(not r['discord_id'] or (link and link[0]==r['discord_id']),'Verify your Discord account first.',403)
    require(d.get('certify')=='yes','Confirm acknowledgment.',400)
    require(c.execute("UPDATE personnel_rides SET signature_status='Signed',signed_by=?,signed_at=?,target_id=COALESCE(target_id,?) WHERE id=? AND signature_status='Pending Signature'",(identity(u),now(),u['id'],r['id'])).rowcount==1,'Already signed or historical record.',409)
    audit(c,u,'Ride-along signed','RA-'+str(r['id']))
    return {'number':'RA-'+str(r['id'])}
def create_loa(c,u,d,require,audit,now):
    require(active(u),'Active personnel required.',403)
    start,end=d.get('start',''),d.get('return_date','')
    try:valid=date.fromisoformat(start)<date.fromisoformat(end)
    except (ValueError,TypeError):valid=False
    require(valid,'Return date must follow start date.',400)
    reason=d.get('reason','')
    require(isinstance(reason,str) and 3<=len(reason.strip())<=3000,'Enter a reason.',400)
    require(not c.execute("SELECT 1 FROM personnel_loa WHERE user_id=? AND status IN ('Pending','Approved') AND start<? AND return_date>?",(u['id'],end,start)).fetchone(),'Overlapping leave request.',409)
    link=c.execute('SELECT discord_id FROM discord_links WHERE user_id=?',(u['id'],)).fetchone()
    require(not manual_loa_overlap(c,u['id'],link[0] if link else '',start,end),'Overlapping approved manual leave.',409)
    rid=c.execute('INSERT INTO personnel_loa(user_id,author,start,return_date,reason,created) VALUES(?,?,?,?,?,?)',(u['id'],identity(u),start,end,reason.strip(),now())).lastrowid
    audit(c,u,'LOA requested','LOA-'+str(rid));return {'number':'LOA-'+str(rid)}
def manual_loa_overlap(c,target,uid,start,end):
    return c.execute("""SELECT 1 FROM personnel_manual_loa
        WHERE status='Approved' AND start<? AND return_date>?
        AND ((user_id IS NOT NULL AND user_id=?) OR (discord_id<>'' AND discord_id=?))""",(end,start,target,uid)).fetchone()
def create_manual_loa(c,u,d,levels,require,one,integer,audit,now):
    require(command_clearance(u,levels),'Captain+ required.',403)
    mode=d.get('recipient_mode')
    require(mode in ('account','discord'),'Choose a recipient method.',400)
    t=None;uid=''
    if mode=='account':
        require(bool(d.get('target_id')),'Select a personnel account.',400)
        t=one(c,'SELECT * FROM users WHERE id=? AND active=1 AND deleted=0',(integer(d,'target_id'),))
        require(t and t['id']!=u['id'],'Select another active personnel account.',400)
        link=c.execute('SELECT discord_id FROM discord_links WHERE user_id=?',(t['id'],)).fetchone()
        uid=link[0] if link else ''
    else:
        uid=d.get('discord_id','')
        require(isinstance(uid,str) and discord_auth.snow(uid.strip()),'Enter a valid Discord user ID.',400)
        uid=uid.strip()
        try:member=discord_auth.member(uid,fresh=True)
        except discord_auth.DiscordError:require(False,'Discord user could not be verified in the ACRP server.',400)
        require(not member.get('user',{}).get('bot'),'Select a human server member.',400)
        t=one(c,'SELECT u.* FROM users u JOIN discord_links l ON l.user_id=u.id WHERE l.discord_id=? AND u.active=1 AND u.deleted=0',(uid,))
        require(not t or t['id']!=u['id'],'Cannot authorize your own leave.',403)
        require(not c.execute('SELECT 1 FROM discord_links WHERE user_id=? AND discord_id=?',(u['id'],uid)).fetchone(),'Cannot authorize your own leave.',403)
    start,end=d.get('start',''),d.get('return_date','')
    try:valid=date.fromisoformat(start)<date.fromisoformat(end) and len(start)==len(end)==10
    except (ValueError,TypeError):valid=False
    require(valid,'Return date must follow start date.',400)
    kind=d.get('leave_type')
    require(kind in ('Personal','Scheduled absence','Emergency','Administrative','Other'),'Choose a leave category.',400)
    def field(k,label,minimum,maximum):
        v=d.get(k,'')
        require(isinstance(v,str) and minimum<=len(v.strip())<=maximum,'Complete '+label,400)
        return v.strip()
    reason=field('reason','leave reason',3,3000)
    note=field('note','command authorization notes',3,3000)
    contact=field('contact_plan','contact arrangements',0,1000)
    returns=field('return_plan','return-to-duty instructions',0,1000)
    require(d.get('certify')=='yes','Confirm command authorization.',400)
    target=t['id'] if t else None
    require(not manual_loa_overlap(c,target,uid,start,end),'Overlapping approved manual leave.',409)
    if target is not None:
        require(not c.execute("SELECT 1 FROM personnel_loa WHERE user_id=? AND status IN ('Pending','Approved') AND start<? AND return_date>?",(target,end,start)).fetchone(),'An overlapping personnel leave request already exists. Review the existing request instead.',409)
    if t:author=identity(t)
    else:
        user=member.get('user',{})
        author=str(member.get('nick') or user.get('global_name') or user.get('username') or 'Discord member')[:100]+' / Discord '+uid
    stamp=now()
    rid=c.execute("""INSERT INTO personnel_manual_loa(user_id,discord_id,author,start,return_date,reason,leave_type,contact_plan,return_plan,created,reviewer,note,reviewed)
        VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)""",(target,uid,author,start,end,reason,kind,contact,returns,stamp,identity(u),note,stamp)).lastrowid
    audit(c,u,'Manual LOA approved','MLOA-'+str(rid))
    return {'number':'MLOA-'+str(rid)}
def review_loa(c,u,d,levels,require,one,integer,audit,now):
    require(command_clearance(u,levels),'Captain+ required.',403)
    r=one(c,'SELECT * FROM personnel_loa WHERE id=?',(integer(d,'id'),))
    require(r and r['status']=='Pending','Request not pending.',409)
    require(r['user_id']!=u['id'],'Independent review required.',403)
    decision,note=d.get('decision'),d.get('note','')
    require(decision in ('Approved','Denied') and isinstance(note,str) and 3<=len(note.strip())<=3000,'Select decision and enter notes.',400)
    if decision=='Approved':
        link=c.execute('SELECT discord_id FROM discord_links WHERE user_id=?',(r['user_id'],)).fetchone()
        require(not manual_loa_overlap(c,r['user_id'],link[0] if link else '',r['start'],r['return_date']),'Overlapping approved manual leave.',409)
    require(c.execute("UPDATE personnel_loa SET status=?,reviewer=?,note=?,reviewed=? WHERE id=? AND status='Pending'",(decision,identity(u),note.strip(),now(),r['id'])).rowcount==1,'Already reviewed.',409)
    audit(c,u,'LOA '+decision,'LOA-'+str(r['id']));return {'number':'LOA-'+str(r['id'])}
def create_log(c,u,d,require,audit,now):
    require(active(u),'Active personnel account required.',403)
    detail=fields(d,LOG_FIELDS,require)
    rid=c.execute('INSERT INTO personnel_activity_logs(user_id,author_name,details,created) VALUES(?,?,?,?)',(u['id'],identity(u),json.dumps(detail,ensure_ascii=False),now())).lastrowid
    audit(c,u,'Private activity log submitted','AL-'+str(rid));return {'number':'AL-'+str(rid)}
def review_log(c,u,d,levels,require,one,integer,audit,now):
    require(command_clearance(u,levels),'Captain+ required.',403)
    r=one(c,'SELECT * FROM personnel_activity_logs WHERE id=?',(integer(d,'id'),))
    require(r and r['status']=='Pending Review','Activity log not pending.',409)
    require(r['user_id']!=u['id'],'Independent command review required.',403)
    decision,note=d.get('decision'),d.get('review_note','')
    require(decision in ('Approved','Denied'),'Invalid decision.',400)
    require(isinstance(note,str) and 3<=len(note.strip())<=3000,'Enter review notes.',400)
    changed=c.execute("UPDATE personnel_activity_logs SET status=?,reviewer=?,review_note=?,reviewed=? WHERE id=? AND status='Pending Review'",(decision,identity(u),note.strip(),now(),r['id'])).rowcount
    require(changed==1,'Activity log already reviewed.',409)
    audit(c,u,'Activity log '+decision.lower(),'AL-'+str(r['id']));return {'number':'AL-'+str(r['id'])}
def deliver(db,now):
    with db() as c:
        jobs=c.execute("SELECT id,discord_id FROM personnel_rides WHERE dm_status='Queued' AND next_attempt<=? ORDER BY id LIMIT 5",(now,)).fetchall()
    for rid,uid in jobs:
        with db() as c:
            claim=c.execute("UPDATE personnel_rides SET next_attempt=? WHERE id=? AND dm_status='Queued' AND next_attempt<=?",(now+600,rid,now))
            if claim.rowcount!=1:continue
        try:
            member=discord_auth.member(uid,fresh=True)
            if member.get('user',{}).get('bot'):continue
            channel=discord_auth.bot('/users/@me/channels',method='POST',data={'recipient_id':uid})
            if not discord_auth.snow(channel.get('id')):continue
            # Only a record reference is sent to Discord; detailed evaluations stay private.
            receipt=discord_auth.bot('/channels/'+channel['id']+'/messages',method='POST',data={'content':'MDPD | Field Training Division\nA ride-along record (RA-'+str(rid)+') has been created for your account. Open https://mdpd-production.up.railway.app/ and sign in or link your verified Discord account to view it in My Personnel File. Review the full record and select Sign ride-along to acknowledge receipt.','components':[{'type':1,'components':[{'type':2,'style':5,'label':'Review & Sign','url':'https://mdpd-production.up.railway.app/?ride_sign='+str(rid)}]}],'allowed_mentions':{'parse':[]},'nonce':'ride-'+str(rid),'enforce_nonce':True})
            if not discord_auth.snow(receipt.get('id')):continue
            with db() as c:c.execute("UPDATE personnel_rides SET dm_status='Delivered' WHERE id=?",(rid,))
        except discord_auth.DiscordError:
            print('[MDPD] Ride-along DM unavailable; retry scheduled.',flush=True)
def worker(db):
    while True:
        try:deliver(db,int(time.time()))
        except Exception as exc:print('[MDPD] Ride-along worker: '+type(exc).__name__,flush=True)
        time.sleep(60)
