"""Public fictional ACRP recruitment, private command review."""
import json,re,time,secrets
from html import escape
from urllib.parse import parse_qs,urlsplit
from datetime import datetime,timezone
from division_center import command_clearance
import discord_auth
APPROVAL_ROLES=('1577444644118069279','1577444645196136630')
QUESTIONS=[["motivation","Why do you want to join MDPD?","Explain your interest in our department, what you hope to contribute and why you are choosing Atlantic Coast RP."],["experience","Describe your roleplay experience.","Discuss previous communities, responsibilities, relevant training and what you learned. New players may explain how they plan to learn."],["professionalism","What does professional police roleplay mean to you?","Explain how you would represent the department, communicate respectfully and maintain fair roleplay."],["policy","How would you respond if you were unsure about a departmental policy?","Describe how you would seek clarification, follow the chain of command and avoid acting outside your authorization."],["conflict","How would you handle a disagreement with another player?","Explain how you would de-escalate an out-of-character dispute, respect server rules and seek staff assistance."],["driving","Explain our expectations for safe departmental driving.","Describe the difference between routine patrol and authorized Code 3 or pursuit roleplay, and why driving accountability matters."],["accountability","How would you comply with body camera and reporting requirements?","Explain how you would document your roleplay, respond to a request for footage and report mistakes honestly."],["teamwork","Describe a time you worked as part of a team.","Explain your contribution, how you communicated and how you handled feedback or a challenge."],["availability","What is your availability for patrols, briefings and training?","Provide your time zone and typical availability. Explain how you would communicate absences or scheduling conflicts."],["development","How would you approach the academy and field training process?","Describe your learning goals, willingness to accept correction and how you would demonstrate readiness for independent roleplay."]]
def migrate(c):
    c.execute("""CREATE TABLE IF NOT EXISTS mdpd_recruitment(
    id INTEGER PRIMARY KEY AUTOINCREMENT, discord_id TEXT NOT NULL, discord_name TEXT NOT NULL,
    rp_name TEXT NOT NULL, answers TEXT NOT NULL, created TEXT NOT NULL, created_epoch INTEGER NOT NULL,
    status TEXT NOT NULL DEFAULT 'Pending Review', reviewer TEXT NOT NULL DEFAULT '',
    review_note TEXT NOT NULL DEFAULT '', reviewed TEXT NOT NULL DEFAULT '')""")
    c.execute("CREATE UNIQUE INDEX IF NOT EXISTS mdpd_recruitment_pending ON mdpd_recruitment(discord_id) WHERE status='Pending Review'")
    columns={r[1] for r in c.execute('PRAGMA table_info(mdpd_recruitment)')}
    for name,definition in [('role_status',"TEXT NOT NULL DEFAULT 'Not requested'"),('role_note',"TEXT NOT NULL DEFAULT ''"),('role_next_attempt','INTEGER NOT NULL DEFAULT 0')]:
        if name not in columns:c.execute('ALTER TABLE mdpd_recruitment ADD COLUMN '+name+' '+definition)
def validate(d):
    def field(key,minimum,maximum):
        value=d.get(key,'')
        if not isinstance(value,str) or not minimum<=len(value.strip())<=maximum:
            raise ValueError('Complete every required field within the stated length limits.')
        return value.strip()
    uid=field('discord_id',15,22)
    if not re.fullmatch(r'[0-9]{15,22}',uid):raise ValueError('Enter a valid numeric Discord user ID.')
    name=field('discord_name',2,80);rp=field('rp_name',2,80)
    answers={k:field(k,40,2000) for k,_,_ in QUESTIONS}
    if d.get('certify')!='yes':raise ValueError('Confirm the application declaration.')
    if d.get('website',''):raise ValueError('Unable to submit application.')
    return uid,name,rp,answers
def submit(c,d,epoch=None):
    uid,name,rp,answers=validate(d)
    epoch=int(time.time()) if epoch is None else epoch
    if c.execute("SELECT 1 FROM mdpd_recruitment WHERE discord_id=? AND status='Pending Review'",(uid,)).fetchone():
        raise ValueError('An application for this Discord ID is already pending review.')
    if c.execute('SELECT count(*) FROM mdpd_recruitment WHERE created_epoch>?',(epoch-3600,)).fetchone()[0]>=60:
        raise ValueError('Recruitment is temporarily busy. Please try again later.')
    stamp=datetime.fromtimestamp(epoch,timezone.utc).isoformat()
    import sqlite3
    try:
        return c.execute('INSERT INTO mdpd_recruitment(discord_id,discord_name,rp_name,answers,created,created_epoch) VALUES(?,?,?,?,?,?)',(uid,name,rp,json.dumps(answers,ensure_ascii=False),stamp,epoch)).lastrowid
    except sqlite3.IntegrityError:raise ValueError('An application for this Discord ID is already pending review.')
def state(c,u,levels,rows):
    if not command_clearance(u,levels):return {'command':False,'records':[]}
    records=rows(c,'SELECT * FROM mdpd_recruitment ORDER BY id DESC',())
    for r in records:r['answers']=json.loads(r['answers'])
    return {'command':True,'records':records,'questions':QUESTIONS}
def review(c,u,d,levels,require,audit,now,integer):
    require(command_clearance(u,levels),'Captain+ required.',403)
    rid=integer(d,'id');decision=d.get('decision');note=d.get('review_note','')
    require(decision in ('Approved','Denied'),'Invalid decision.',400)
    require(isinstance(note,str) and 3<=len(note.strip())<=3000,'Provide review notes.',400)
    if decision=='Approved':require(d.get('identity_verified')=='yes','Confirm that you verified the applicant Discord identity.',400)
    reviewer=(u.get('display_name') or u.get('fivem') or u.get('username') or 'Command')+' / '+u['rank']
    changed=c.execute("UPDATE mdpd_recruitment SET status=?,reviewer=?,review_note=?,reviewed=?,role_status=?,role_note=?,role_next_attempt=0 WHERE id=? AND status='Pending Review'",(decision,reviewer,note.strip(),now(),'Queued' if decision=='Approved' else 'Not applicable','Awaiting Discord role assignment' if decision=='Approved' else '',rid)).rowcount
    require(changed==1,'Application no longer pending.',409)
    audit(c,u,'Department application '+decision.lower(),'MDPD-APP-'+str(rid))
    return {'number':'MDPD-APP-'+str(rid)}
def assign_roles(uid):
    # Only the two configured recruitment roles, never arbitrary client role IDs.
    if discord_auth.config()['GUILD_ID']!='1577067731960991847':raise discord_auth.DiscordError('Configured server mismatch.')
    catalog={r['id']:r for r in discord_auth.role_catalog(fresh=True)}
    for rid in APPROVAL_ROLES:
        role=catalog.get(rid)
        if not role or role.get('managed') or rid==discord_auth.config()['GUILD_ID']:
            raise discord_auth.DiscordError('Configured recruitment role is missing or managed.')
        if int(role.get('permissions','0')) & (8|32|268435456):
            raise discord_auth.DiscordError('Recruitment role has administrative permissions; check role configuration.')
    member=discord_auth.member(uid,fresh=True)
    if member.get('user',{}).get('bot'):raise discord_auth.DiscordError('Cannot assign recruitment roles to a bot.')
    for rid in APPROVAL_ROLES:
        if rid not in member['roles']:
            discord_auth.bot(discord_auth.guild_path()+'/members/'+uid+'/roles/'+rid,method='PUT')
    confirmed=discord_auth.member(uid,fresh=True)
    if not set(APPROVAL_ROLES).issubset(confirmed['roles']):raise discord_auth.DiscordError('Both role assignments have not yet been confirmed.')
    return 'Both configured Discord roles verified.'
def process_roles(db,epoch=None):
    epoch=int(time.time()) if epoch is None else epoch
    with db() as c:
        row=c.execute("SELECT id,discord_id FROM mdpd_recruitment WHERE status='Approved' AND role_status IN ('Queued','Retrying') AND role_next_attempt<=? ORDER BY id LIMIT 1",(epoch,)).fetchone()
        if not row:return False
        rid,uid=row[0],row[1]
        if c.execute("UPDATE mdpd_recruitment SET role_status='Retrying',role_next_attempt=? WHERE id=? AND status='Approved' AND role_status IN ('Queued','Retrying') AND role_next_attempt<=?",(epoch+300,rid,epoch)).rowcount!=1:return False
    try:
        note=assign_roles(uid);status='Assigned'
    except discord_auth.DiscordError as e:
        status='Retrying';note=str(e)[:300]
    except Exception:
        status='Retrying';note='Discord role assignment unavailable. Check bot permissions and role configuration.'
    with db() as c:
        c.execute('UPDATE mdpd_recruitment SET role_status=?,role_note=? WHERE id=? AND status=\'Approved\'',(status,note,rid))
    print('[MDPD] Recruitment role assignment MDPD-APP-'+str(rid)+': '+status,flush=True)
    return True
def role_worker(db):
    while True:
        try:process_roles(db)
        except Exception as e:print('[MDPD] Recruitment role worker retry: '+type(e).__name__,flush=True)
        time.sleep(15)
CSS="""*{box-sizing:border-box}body{margin:0;background:#f0f4f1;color:#193b2a;font:16px system-ui,sans-serif;line-height:1.55}header{background:#103b2b;color:#fff;border-bottom:4px solid #d4af52;padding:22px max(20px,calc((100vw - 900px)/2))}header img{float:left;width:78px;height:78px;object-fit:contain;background:white;border-radius:10px;padding:4px;margin:0 16px 12px 0}header{display:flow-root}header small{color:#e6ce85;letter-spacing:.14em;font-weight:700}header h1{font-size:clamp(25px,5vw,40px);line-height:1.12;margin:8px 0}header p{margin:0;color:#dbe9df}main{max-width:900px;margin:24px auto;padding:0 16px 40px}a{color:#1c6440;font-weight:650}header a{color:#fff}.panel{background:white;border:1px solid #cbdad0;border-radius:16px;padding:clamp(18px,4vw,32px);margin:18px 0;box-shadow:0 8px 24px #103b2b0b}h2{margin:0 0 8px;font-size:24px}h3{font-size:17px;margin:0 0 8px}.muted{color:#53695b;font-size:14px}label{display:block;font-weight:650;margin:18px 0 6px}input,textarea{font:inherit;width:100%;border:1px solid #b8c9bd;border-radius:9px;padding:12px;background:#f8faf9;color:#173a28}textarea{min-height:125px;resize:vertical}input:focus,textarea:focus{outline:2px solid #36794e;outline-offset:2px}.question{border-top:1px solid #dce6df;padding:18px 0}.question label{margin:0}.num{color:#8b6a19;font-weight:750;margin-right:8px}.question p{margin:6px 0 12px}.actions{display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;margin-top:24px}button,.button{font:inherit;font-weight:700;border:1px solid #1b5537;background:#d4af52;color:#103b2b;padding:12px 20px;border-radius:9px;cursor:pointer;text-decoration:none}button.secondary{background:white;color:#174a35}.check{display:flex;align-items:flex-start;gap:10px}.check input{width:20px;margin-top:5px;flex:none}.error{padding:14px;border-left:4px solid #a13b37;background:#fff1f0;color:#822e2a}.progress{display:none}.enhanced .progress{display:block}.progress progress{width:100%;accent-color:#174a35;height:12px}.steps{display:flex;gap:8px;flex-wrap:wrap;color:#52695a;font-size:13px}.steps span{padding:6px 10px;background:#e6eee8;border-radius:6px}.steps span[aria-current=step]{background:#174a35;color:white}.wizard-controls{display:none}.enhanced .wizard-controls{display:flex}.enhanced .fallback-submit{display:none}[hidden]{display:none!important}.trap{position:absolute;left:-10000px;width:1px;height:1px;overflow:hidden}.receipt{font-size:28px;font-weight:750;color:#174a35}footer{font-size:12px;color:#53695b;text-align:center}"""
CSS += """body{background:#f3f6fa;color:#14243b;color-scheme:light}header{background:#102b4d;border-color:#477fb6}header small,header p{color:#e3edf9}header img{background:transparent}.panel{background:#fff;border-color:#d5dfeb;box-shadow:0 8px 24px #102b4d0b}h2,h3,label{color:#102b4d}.muted,footer{color:#43566e}a,.num,.receipt{color:#173e6c}input,textarea,select{background:#fff;color:#14243b;border-color:#b8c9dc;accent-color:#173e6c}input:focus,textarea:focus{outline-color:#315c8b}.question{border-color:#d5dfeb}.steps{color:#43566e}.steps span{background:#edf3fa;color:#173e6c}.steps span[aria-current=step],button,.button{background:#173e6c;color:#fff;border-color:#173e6c}button.secondary{background:#fff;color:#173e6c;border-color:#b8c9dc}.progress progress{accent-color:#173e6c}.error{background:#fff1f2;color:#962638}"""
CSS += """body{color:#111}main h2,main h3,main label,main .num,main .receipt{color:#111}main p,main .muted,footer{color:#404040}main input,main textarea,main select{color:#111;background:#fff}main input::placeholder,main textarea::placeholder{color:#555}.steps span{color:#111}.steps span[aria-current=step],button,.button{color:#fff}button.secondary{color:#111}.error{color:#962638}"""

def shell(body):
    return '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>MDPD Recruitment | Atlantic Coast RP</title><style>'+CSS+'</style><script defer src="/api/mdpd-apply.js"></script></head><body><header><img src="/mdpd-official-logo.png" alt="MDPD official logo"><small>ATLANTIC COAST ROLEPLAY • RECRUITMENT</small><h1>Miami-Dade Police Department</h1><p>Serve with integrity. Lead with professionalism.</p></header><main><a href="/">← Return to personnel portal</a>'+body+'<footer>MDPD • Office of Command Staff • Fictional roleplay recruitment, not real-world employment</footer></main></body></html>'
def form(d=None,error=''):
    d=d or {}
    def val(k):return escape(str(d.get(k,'')),quote=True)
    parts=['<section class="panel"><h2>Apply for MDPD Today</h2><p>Begin your journey with the department. Complete all ten written questions thoughtfully. Your application will be reviewed privately by Command Staff.</p><p class="muted">Use your roleplay identity and Discord contact details only. Do not provide real addresses, legal names, passwords or other sensitive personal information. Discord details are self-reported and will be verified by command during recruitment.</p></section>']
    if error:parts.append('<p class="error" role="alert">'+escape(error)+'</p>')
    parts.append('<form id="recruitment" method="post" action="/api/mdpd-apply"><section class="panel progress"><div class="steps"><span>01 Identity</span><span>02 Motivation &amp; conduct</span><span>03 Readiness &amp; submission</span></div><p id="step-label"></p><progress max="3" value="1"></progress></section><section class="panel" data-step><h2>01 · Applicant information</h2><label for="rp_name">Roleplay / FiveM name</label><input id="rp_name" name="rp_name" required minlength="2" maxlength="80" value="'+val('rp_name')+'"><label for="discord_name">Discord username</label><input id="discord_name" name="discord_name" required minlength="2" maxlength="80" value="'+val('discord_name')+'"><label for="discord_id">Discord user ID</label><input id="discord_id" name="discord_id" inputmode="numeric" pattern="[0-9]{15,22}" required value="'+val('discord_id')+'"><p class="muted">Enable Developer Mode in Discord, then copy your user ID.</p><div class="trap" aria-hidden="true"><label>Leave blank<input name="website" tabindex="-1" autocomplete="off"></label></div></section>')
    for start,title in [(0,'02 · Motivation & conduct'),(5,'03 · Operational readiness')]:
        parts.append('<section class="panel" data-step><h2>'+title+'</h2><p class="muted">Write 40–2,000 characters per answer. Use your own words and specific examples.</p>')
        for i,(k,label,hint) in enumerate(QUESTIONS[start:start+5],start+1):
            parts.append('<div class="question"><label for="'+k+'"><span class="num">'+str(i).zfill(2)+'</span>'+escape(label)+'</label><p class="muted">'+escape(hint)+'</p><textarea id="'+k+'" name="'+k+'" required minlength="40" maxlength="2000">'+val(k)+'</textarea></div>')
        if start==5:parts.append('<label class="check"><input type="checkbox" name="certify" value="yes" required'+(' checked' if d.get('certify')=='yes' else '')+'>I confirm these answers are my own, understand this is a fictional roleplay department, and agree to follow community and departmental policies. I understand submission does not grant a rank, Discord role or portal access.</label>')
        parts.append('</section>')
    parts.append('<div class="actions wizard-controls"><button type="button" class="secondary" id="previous">Back</button><button type="button" id="next">Continue</button><button type="submit" id="finish" hidden>Submit application</button></div><div class="actions fallback-submit"><button type="submit">Submit application</button></div></form>')
    return shell(''.join(parts))
JS="""(()=>{const f=document.getElementById('recruitment');if(!f)return;const steps=[...f.querySelectorAll('[data-step]')],labels=[...f.querySelectorAll('.steps span')],prev=document.getElementById('previous'),next=document.getElementById('next'),finish=document.getElementById('finish');let i=0;function show(){steps.forEach((s,n)=>s.hidden=n!==i);labels.forEach((s,n)=>n===i?s.setAttribute('aria-current','step'):s.removeAttribute('aria-current'));f.querySelector('progress').value=i+1;document.getElementById('step-label').textContent='Step '+(i+1)+' of '+steps.length;prev.disabled=i===0;next.hidden=i===steps.length-1;finish.hidden=!next.hidden}function valid(){for(const el of steps[i].querySelectorAll('input,textarea'))if(!el.reportValidity())return false;return true}prev.onclick=()=>{if(i>0){i--;show();f.scrollIntoView({block:'start'})}};next.onclick=()=>{if(valid()&&i<steps.length-1){i++;show();f.scrollIntoView({block:'start'})}};f.addEventListener('invalid',e=>{const n=steps.findIndex(s=>s.contains(e.target));if(n>=0&&n!==i){i=n;show()}},true);f.addEventListener('submit',e=>{if(i!==steps.length-1){e.preventDefault();if(valid()){i++;show()}}else if(valid()){finish.disabled=true;finish.textContent='Submitting…'}else e.preventDefault()});f.classList.add('enhanced');show()})();"""
def respond(h,body,status=200,typ='text/html; charset=utf-8'):
    raw=body.encode('utf-8')
    h.send_response(status);h.send_header('Content-Type',typ);h.send_header('Content-Length',str(len(raw)))
    h.send_header('Cache-Control','no-store');h.send_header('X-Content-Type-Options','nosniff')
    h.send_header('Content-Security-Policy',"default-src 'none'; style-src 'unsafe-inline'; img-src 'self'; script-src 'self'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'")
    h.end_headers();h.wfile.write(raw)
def public_route(h,method,path,db):
    if path not in ('/api/mdpd-apply','/api/mdpd-apply.js'):return False
    if method=='GET':
        respond(h,JS,typ='application/javascript; charset=utf-8') if path.endswith('.js') else respond(h,form())
        return True
    if method!='POST' or path.endswith('.js'):
        respond(h,shell('<p>Method not allowed.</p>'),405);return True
    d={}
    try:
        origin=h.headers.get('Origin','')
        if origin and (urlsplit(origin).netloc.lower()!=h.headers.get('Host','').lower() or urlsplit(origin).scheme not in ('http','https')):
            raise ValueError('Open the application directly on the personnel portal.')
        length=int(h.headers.get('Content-Length','0'))
        if not 0<length<=100000 or h.headers.get('Content-Type','').split(';')[0]!='application/x-www-form-urlencoded':
            raise ValueError('Invalid application submission.')
        data=parse_qs(h.rfile.read(length).decode('utf-8'),keep_blank_values=True,max_num_fields=20)
        if any(len(v)!=1 for v in data.values()):raise ValueError('Invalid application fields.')
        d={k:v[0] for k,v in data.items()}
        with db() as c:rid=submit(c,d)
    except (ValueError,UnicodeError) as e:
        respond(h,form(d,str(e)),400);return True
    respond(h,shell('<section class="panel"><small>APPLICATION RECEIVED</small><h2>Thank you for applying to MDPD.</h2><p class="receipt">MDPD-APP-'+str(rid)+'</p><p>Your application is pending Command Staff review. Keep this reference and monitor Discord for recruitment contact. Submission does not grant access or a rank.</p><a class="button" href="/">Return to portal</a></section>'),201)
    return True
