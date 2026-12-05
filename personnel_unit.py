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
    def unpack(rs):return [{**r,'details':json.loads(r['details'])} for r in rs]
    people=rows(c,'SELECT id,display_name,fivem,rank,callsign FROM users WHERE active=1 AND deleted=0 AND id<>? ORDER BY callsign',(u['id'],)) if tr else []
    return {'trainer':tr,'command':cmd,'rides':unpack(rides),'my_rides':unpack(my),'logs':unpack(logs),'queue':unpack(queue),'people':people}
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
    rid=c.execute('INSERT INTO personnel_rides(author_id,author_name,target_id,discord_id,recipient,details,created,dm_status) VALUES(?,?,?,?,?,?,?,?)',(u['id'],identity(u),t['id'] if t else None,uid,recipient,json.dumps(detail,ensure_ascii=False),now(),'Queued' if uid else 'No linked Discord ID')).lastrowid
    audit(c,u,'Ride-along created','RA-'+str(rid));return {'number':'RA-'+str(rid)}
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
            receipt=discord_auth.bot('/channels/'+channel['id']+'/messages',method='POST',data={'content':'MDPD | Field Training Division\nA ride-along record (RA-'+str(rid)+') has been created for your account. Open https://mdpd-production.up.railway.app/ and sign in or link your verified Discord account to view it in My Personnel File. Contact your FTO with questions.','allowed_mentions':{'parse':[]},'nonce':'ride-'+str(rid),'enforce_nonce':True})
            if not discord_auth.snow(receipt.get('id')):continue
            with db() as c:c.execute("UPDATE personnel_rides SET dm_status='Delivered' WHERE id=?",(rid,))
        except discord_auth.DiscordError:
            print('[MDPD] Ride-along DM unavailable; retry scheduled.',flush=True)
def worker(db):
    while True:
        try:deliver(db,int(time.time()))
        except Exception as exc:print('[MDPD] Ride-along worker: '+type(exc).__name__,flush=True)
        time.sleep(60)
