"""Private website-only roleplay contact tickets and support workspace."""
import hashlib,hmac,secrets,time,re,sqlite3
from datetime import datetime,timezone
from html import escape
from urllib.parse import parse_qs
import audit_purge
from mdpd_recruitment import CSS,respond
PATH='/api/mdpd-contact'
PORTAL_ORIGIN='https://mdpd-production.up.railway.app'
CATEGORIES=('General inquiry','Recruitment','Personnel support','Website support','Command inquiry')
def migrate(c):
    c.execute("""CREATE TABLE IF NOT EXISTS contact_tickets(
      id INTEGER PRIMARY KEY AUTOINCREMENT, key_hash TEXT NOT NULL, name TEXT NOT NULL,
      category TEXT NOT NULL, subject TEXT NOT NULL, message TEXT NOT NULL, created INTEGER NOT NULL,
      assignee TEXT NOT NULL DEFAULT '', channel TEXT NOT NULL DEFAULT '', notice TEXT NOT NULL DEFAULT '',
      cursor TEXT NOT NULL DEFAULT '', next_attempt INTEGER NOT NULL DEFAULT 0,
      status TEXT NOT NULL DEFAULT 'Queued')""")
    c.execute("""CREATE TABLE IF NOT EXISTS contact_replies(
      message_id TEXT PRIMARY KEY, ticket_id INTEGER NOT NULL REFERENCES contact_tickets(id),
      author TEXT NOT NULL, message TEXT NOT NULL, created INTEGER NOT NULL)""")
    c.execute("CREATE TABLE IF NOT EXISTS contact_commands(message_id TEXT PRIMARY KEY, result TEXT NOT NULL)")
    c.execute("CREATE INDEX IF NOT EXISTS contact_ticket_key_lookup ON contact_tickets(key_hash)")
    c.execute("CREATE TABLE IF NOT EXISTS contact_form_tokens(token_hash TEXT PRIMARY KEY, expires INTEGER NOT NULL)")
    # Old Discord delivery ledgers are retained for migration/cleanup only. No Discord calls are made.
    c.execute("""CREATE TABLE IF NOT EXISTS website_support_access(
        user_id INTEGER PRIMARY KEY, granted_by INTEGER NOT NULL, granted_at INTEGER NOT NULL)""")
    cols={r[1] for r in c.execute("PRAGMA table_info(contact_tickets)")}
    if 'staff_account' not in cols:
        c.execute("ALTER TABLE contact_tickets ADD COLUMN staff_account INTEGER")
        c.execute("UPDATE contact_tickets SET status='Open',assignee='' WHERE status<>'Closed'")
    cols={r[1] for r in c.execute("PRAGMA table_info(contact_replies)")}
    if 'origin' not in cols:c.execute("ALTER TABLE contact_replies ADD COLUMN origin TEXT NOT NULL DEFAULT 'staff'")
    c.execute("CREATE INDEX IF NOT EXISTS website_support_messages ON contact_replies(ticket_id,created)")
def digest(key):return hashlib.sha256(key.encode()).hexdigest()
def stamp(t):return datetime.fromtimestamp(t,timezone.utc).strftime('%Y-%m-%d %H:%M UTC')
def create(c,d,epoch=None):
    epoch=int(time.time()) if epoch is None else epoch
    def field(k,a,b):
        v=d.get(k,'')
        if not isinstance(v,str) or not a<=len(v.strip().encode('utf-16-le'))//2<=b:raise ValueError({'name':'Enter your roleplay name (1–80 characters).','category':'Select an inquiry category.','subject':'Enter a subject (1–100 characters).','message':'Enter a message (1–3000 characters).'}[k])
        return v.strip()
    name=field('name',1,80);category=field('category',1,80);subject=field('subject',1,100);message=field('message',1,3000)
    if category not in CATEGORIES:raise ValueError('Select a valid inquiry category.')
    if d.get('certify')!='yes':raise ValueError('Confirm the private message declaration before submitting.')
    if d.get('website'):raise ValueError('Unable to submit. Please leave the anti-spam field blank.')
    c.execute('BEGIN IMMEDIATE')
    if c.execute('SELECT count(*) FROM contact_tickets WHERE created>?',(epoch-3600,)).fetchone()[0]>=30:raise ValueError('Contact requests are temporarily busy. Try again later.')
    # 24 independent decimal digits (~80 bits); never use the sequential ticket ID as a secret.
    while True:
        key=str(secrets.randbelow(10**24)).zfill(24)
        if not c.execute('SELECT 1 FROM contact_tickets WHERE key_hash=?',(digest(key),)).fetchone():break
    rid=c.execute('INSERT INTO contact_tickets(key_hash,name,category,subject,message,created,status) VALUES(?,?,?,?,?,?,?)',(digest(key),name,category,subject,message,epoch,'Open')).lastrowid
    return rid,key
def lookup(c,ref,key):
    if not isinstance(key,str):return None
    key=key.strip()
    if re.fullmatch(r'[0-9\s-]+',key):key=re.sub(r'[\s-]','',key)
    if not re.fullmatch(r'(?:[0-9]{24}|[A-Za-z0-9_-]{43})',key):return None
    if ref:
        if not isinstance(ref,str) or not re.fullmatch(r'(?:MDPD-TKT-)?[0-9]{1,12}',ref.strip(),re.I):return None
        rid=int(ref.strip().rsplit('-',1)[-1])
        row=c.execute('SELECT * FROM contact_tickets WHERE id=?',(rid,)).fetchone()
    else:
        row=c.execute('SELECT * FROM contact_tickets WHERE key_hash=?',(digest(key),)).fetchone()
    if not row or not hmac.compare_digest(row['key_hash'],digest(key)):return None
    return dict(row)
def shell(body):
    return '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="referrer" content="no-referrer"><title>Contact Us | MDPD</title><script defer src="/api/mdpd-contact.js"></script><style>'+CSS+' .ticket-key{overflow-wrap:anywhere;user-select:all;padding:14px;background:#0d3023;border:1px solid #729065;border-radius:8px;font:16px monospace}.ticket-message{white-space:pre-wrap;overflow-wrap:anywhere}.ticket-reply{border-top:1px solid #56764e;padding:18px 0}select{width:100%;padding:12px;font:inherit;background:#0d3023;color:#f4e5b6;border:1px solid #729065;border-radius:9px}.contact-steps{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px}.contact-steps span{padding:10px;border:1px solid #729065;border-radius:8px;font-size:12px;color:#c8d5b2}.contact-steps [aria-current=step]{background:#d4af52;color:#103b2b;font-weight:750}.contact-progress{display:none}.contact-wizard.enhanced .contact-progress{display:block}.contact-progress progress{width:100%;accent-color:#d4af52}.contact-controls{display:none}.contact-wizard.enhanced .contact-controls{display:flex}.contact-wizard.enhanced .contact-fallback{display:none}.contact-review dd{margin:0 0 16px;white-space:pre-wrap;overflow-wrap:anywhere}.contact-review dt{font-weight:700;color:#e6c66d}.contact-step{min-width:0}.contact-step h2{margin-bottom:10px}@media(max-width:600px){.contact-steps{grid-template-columns:repeat(2,minmax(0,1fr))}}</style></head><body><header><img src="/mdpd-official-logo.png" alt="MDPD logo"><small>ATLANTIC COAST ROLEPLAY · OFFICE OF COMMAND STAFF</small><h1>Contact Us</h1><p>Submit a request or check your private support messages</p></header><main><a href="/">← Homepage</a>'+body+'<footer>Fictional roleplay community only. Not a real police or emergency service.</footer></main></body></html>'
def inbox():
    return '<section class="panel" id="ticket-box"><small>CONTACT STAFF · PRIVATE INBOX</small><h2>Contact Staff</h2><p>Enter the private support key you received when you submitted your request. No account or ticket reference is required.</p><form method="post" action="'+PATH+'"><input type="hidden" name="action" value="view"><label for="support-key">Support key number</label><input id="support-key" name="key" required maxlength="64" type="password" autocomplete="off" autocapitalize="none" spellcheck="false" placeholder="Enter your private support key"><p class="muted">Keep this key private. Older access keys still work.</p><div class="actions"><button type="submit">Open private conversation</button></div></form></section>'
def issue_form_token(c,epoch=None):
    epoch=int(time.time()) if epoch is None else epoch
    c.execute('DELETE FROM contact_form_tokens WHERE expires<?',(epoch,))
    token=secrets.token_urlsafe(32)
    c.execute('INSERT INTO contact_form_tokens VALUES(?,?)',(digest(token),epoch+3600))
    # Bound anonymous form-token storage.
    c.execute('DELETE FROM contact_form_tokens WHERE token_hash IN (SELECT token_hash FROM contact_form_tokens ORDER BY expires DESC LIMIT -1 OFFSET 5000)')
    return token
def consume_form_token(c,token,epoch=None):
    epoch=int(time.time()) if epoch is None else epoch
    return bool(isinstance(token,str) and re.fullmatch(r'[A-Za-z0-9_-]{43}',token) and c.execute('DELETE FROM contact_form_tokens WHERE token_hash=? AND expires>=?',(digest(token),epoch)).rowcount==1)
def form(d=None,token=''):
    d=d or {}
    def val(k):return escape(str(d.get(k,'')),quote=True)
    return ('<section class="panel"><h2>Start a support request</h2><p>Complete four short steps. Your request goes directly to the private website Support Desk. Save your support key to read staff replies and send follow-up messages.</p><div class="actions"><a class="button" href="#ticket-box">Already have a support key?</a></div><p class="muted">Use your roleplay identity only. Do not include sensitive personal information or real police reports.</p></section>'
      '<form class="contact-wizard" id="contact-wizard" method="post" action="'+PATH+'"><input type="hidden" name="action" value="create"><input type="hidden" name="form_token" value="'+escape(token,quote=True)+'">'
      '<section class="panel contact-progress"><div class="contact-steps"><span>01 · Identity</span><span>02 · Category</span><span>03 · Message</span><span>04 · Review</span></div><p id="contact-progress-label" aria-live="polite">Step 1 of 4</p><progress max="4" value="1" aria-label="Contact form progress"></progress></section>'
      '<section class="panel contact-step" data-contact-step><h2>01 · Your information</h2><p>Tell us who is contacting the department. A personnel account is not required.</p><label for="contact-name">Roleplay display name</label><input id="contact-name" name="name" required maxlength="80" value="'+val('name')+'"><div class="trap" aria-hidden="true"><label>Leave blank<input name="website" tabindex="-1" autocomplete="off" data-lpignore="true" data-1p-ignore></label></div></section>'
      '<section class="panel contact-step" data-contact-step><h2>02 · Inquiry details</h2><p>Choose the department support category and a short subject.</p><label for="contact-category">Inquiry category</label><select id="contact-category" name="category" required><option value="">Select category</option>'+''.join('<option'+(' selected' if d.get('category')==x else '')+'>'+escape(x)+'</option>' for x in CATEGORIES)+'</select><label for="contact-subject">Subject</label><input id="contact-subject" name="subject" maxlength="100" required value="'+val('subject')+'"></section>'
      '<section class="panel contact-step" data-contact-step><h2>03 · Your message</h2><p>Explain your question or concern clearly so support staff can assist you.</p><label for="contact-message">Message</label><textarea id="contact-message" name="message" required maxlength="3000" rows="10">'+val('message')+'</textarea><p class="muted" id="contact-count">0 / 3000 characters</p></section>'
      '<section class="panel contact-step" data-contact-step><h2>04 · Review &amp; submit</h2><dl class="contact-review" id="contact-review"></dl><p>Your request is sent privately to authorized website support staff. One staff member can claim the ticket and talk with you in your Contact Staff inbox.</p><label class="check"><input type="checkbox" name="certify" value="yes" required> I understand my message will be shared privately with authorized website support staff.</label><div class="actions contact-fallback"><button>Submit contact request</button></div></section>'
      '<div class="panel actions contact-controls"><button type="button" class="secondary" id="contact-back">Back</button><button type="button" id="contact-next">Continue</button><button type="submit" id="contact-submit" hidden>Submit contact request</button></div></form>')
JS="""(()=>{
const copy=document.querySelector('[data-copy-ticket-key]');
if(copy)copy.addEventListener('click',async()=>{const key=document.getElementById('ticket-access-key');try{await navigator.clipboard.writeText(key.value);copy.textContent='Support key copied';}catch(e){key.focus();key.select();copy.textContent='Select and copy the key';}});
const f=document.getElementById('contact-wizard');if(!f)return;
const steps=[...f.querySelectorAll('[data-contact-step]')],labels=[...f.querySelectorAll('.contact-steps span')],back=f.querySelector('#contact-back'),next=f.querySelector('#contact-next'),submit=f.querySelector('#contact-submit');let i=0;
const fields=['name','category','subject','message'];
function review(){const dl=f.querySelector('#contact-review');dl.replaceChildren();for(const [j,label] of ['Your name','Category','Subject','Message'].entries()){const dt=document.createElement('dt'),dd=document.createElement('dd');dt.textContent=label;dd.textContent=f.elements[fields[j]].value;dl.append(dt,dd);}}
function show(j,focus=false){i=j;steps.forEach((s,k)=>s.hidden=k!==i);labels.forEach((l,k)=>{if(k===i)l.setAttribute('aria-current','step');else l.removeAttribute('aria-current')});f.querySelector('progress').value=i+1;f.querySelector('#contact-progress-label').textContent='Step '+(i+1)+' of 4';back.disabled=i===0;next.hidden=i===3;submit.hidden=i!==3;if(i===3)review();if(focus){const h=steps[i].querySelector('h2');h.tabIndex=-1;h.focus();}}
function valid(j){for(const e of steps[j].querySelectorAll('input,select,textarea')){if(e.name==='website')continue;const min=e.minLength||0;if(e.required&&e.type!=='checkbox'&&e.value.trim().length<Math.max(1,min)){e.setCustomValidity('Complete this field within the stated length limits.');e.reportValidity();e.setCustomValidity('');return false;}if(!e.reportValidity())return false;}return true;}
f.elements.message.addEventListener('input',()=>f.querySelector('#contact-count').textContent=f.elements.message.value.length+' / 3000 characters');
back.onclick=()=>{if(i>0)show(i-1,true)};next.onclick=()=>{if(valid(i)&&i<3)show(i+1,true)};
f.addEventListener('submit',e=>{if(i!==3){e.preventDefault();next.click();return;}for(let j=0;j<4;j++){show(j);if(!valid(j)){e.preventDefault();return;}}show(3);submit.disabled=true;submit.textContent='Submitting...';});
f.noValidate=true;f.classList.add('enhanced');f.querySelector('#contact-count').textContent=f.elements.message.value.length+' / 3000 characters';show(0);
})();"""

def refresh(rid,key):
    return '<form method="post" action="'+PATH+'"><input type="hidden" name="action" value="view"><input type="hidden" name="key" value="'+escape(key,quote=True)+'"><div class="actions"><button>Refresh ticket box</button><a class="button" href="'+PATH+'">Return to Contact Us</a></div></form>'
def ticket(c,row,key,new=False):
    rid=row['id'];replies=c.execute('SELECT author,message,created,origin FROM contact_replies WHERE ticket_id=? ORDER BY created,rowid',(rid,)).fetchall()
    status='Closed' if row['status']=='Closed' else ('Claimed · Support staff assigned' if row['staff_account'] else 'Open · Awaiting support staff')
    body='<section class="panel"><small>CONTACT STAFF · PRIVATE TICKET</small><h2>MDPD-TKT-'+str(rid)+'</h2><p><strong>'+status+'</strong></p>'
    if new:body+='<section class="ticket-receipt"><h3>Request successfully submitted</h3><p>Your private support key number is ready. Save it before leaving this page. Staff never receive this key.</p><label for="ticket-access-key">Private support key number</label><input id="ticket-access-key" class="ticket-key" readonly value="'+escape(key,quote=True)+'"><div class="actions"><button type="button" data-copy-ticket-key>Copy support key</button></div><p class="muted">Use this number in Contact Staff to read replies and send messages. Anyone with the key can access this ticket. Lost keys cannot be recovered.</p></section>'
    body+='<h3>'+escape(row['subject'])+'</h3><p class="muted">'+escape(row['category'])+' · '+stamp(row['created'])+'</p></section><section class="panel"><h2>Conversation with support staff</h2>'
    body+='<article class="ticket-reply"><strong>You</strong><p class="muted">'+stamp(row['created'])+'</p><p class="ticket-message">'+escape(row['message'])+'</p></article>'
    for r in replies:
        body+='<article class="ticket-reply"><strong>'+('You' if r['origin']=='visitor' else escape(r['author']))+'</strong><p class="muted">'+stamp(r['created'])+'</p><p class="ticket-message">'+escape(r['message'])+'</p></article>'
    if row['status']=='Closed':body+='<p>This historical ticket is closed.</p>'
    else:
        token=issue_form_token(c)
        body+='<form method="post" action="'+PATH+'"><input type="hidden" name="action" value="message"><input type="hidden" name="key" value="'+escape(key,quote=True)+'"><input type="hidden" name="form_token" value="'+escape(token,quote=True)+'"><label for="visitor-message">Message support staff</label><textarea id="visitor-message" name="message" required maxlength="3000" rows="4" placeholder="Type your message here"></textarea><div class="actions"><button type="submit">Send message</button></div></form><p class="muted">Refresh to check for new messages. When staff close a ticket, its conversation is permanently deleted.</p>'
    return shell(body+refresh(rid,key)+'</section>')
def visitor_message(c,key,token,message,epoch=None):
    epoch=int(time.time()) if epoch is None else epoch
    if not isinstance(message,str) or not 1<=len(message.strip().encode('utf-16-le'))//2<=3000:raise ValueError('Enter a message (1–3000 characters).')
    c.execute('BEGIN IMMEDIATE')
    row=lookup(c,'',key)
    if not row or row['status']=='Closed':raise ValueError('This ticket is unavailable or closed.')
    if not consume_form_token(c,token,epoch):raise ValueError('This message form expired or was already submitted. Reopen your ticket.')
    if c.execute("SELECT count(*) FROM contact_replies WHERE ticket_id=? AND origin='visitor' AND created>=?",(row['id'],epoch-60)).fetchone()[0]>=5:raise ValueError('Please wait before sending another message.')
    c.execute("INSERT INTO contact_replies(message_id,ticket_id,author,message,created,origin) VALUES(?,?,?,?,?,'visitor')",('web-'+secrets.token_hex(16),row['id'],row['name'],message.strip(),epoch))
    return row
def public_route(h,method,path,db):
    if path==PATH+'.js' and method=='GET':respond(h,JS,typ='application/javascript; charset=utf-8');return True
    if path!=PATH:return False
    if method=='GET':
        with db() as c:token=issue_form_token(c)
        respond(h,shell(form(token=token)+inbox()));return True
    if method!='POST':respond(h,shell('<p>Method not allowed.</p>'),405);return True
    d={}
    try:
        n=int(h.headers.get('Content-Length','0'))
        if not 0<n<=64000 or h.headers.get('Content-Type','').split(';')[0].strip().lower()!='application/x-www-form-urlencoded':raise ValueError('Invalid request.')
        raw=parse_qs(h.rfile.read(n).decode(),keep_blank_values=True,max_num_fields=12)
        if any(len(v)!=1 for v in raw.values()):raise ValueError('Invalid fields.')
        d={k:v[0] for k,v in raw.items()}
        if d.get('action')=='create':
            # Anonymous submission uses a one-time form token, not proxy-sensitive Origin/Host comparisons.
            # No login cookie or personnel privileges are used here.
            with db() as c:
                if not consume_form_token(c,d.get('form_token','')):raise ValueError('Your form expired or was already submitted. Review the form and try again.')
            with db() as c:
                rid,key=create(c,d);row=lookup(c,'',key);body=ticket(c,row,key,True)
            respond(h,body,201);return True
        if d.get('action')=='message':
            key=d.get('key','').strip()
            with db() as c:
                row=visitor_message(c,key,d.get('form_token',''),d.get('message',''))
                body=ticket(c,row,key)
            respond(h,body,200);return True
        if d.get('action')=='view':
            key=d.get('key','').strip()
            with db() as c:
                row=lookup(c,'',key)
                if not row:raise ValueError('Support key is incorrect. Check the number and try again.')
                body=ticket(c,row,key)
            respond(h,body,200);return True
        raise ValueError('Invalid action.')
    except (ValueError,UnicodeError) as e:
        print('[MDPD] Contact request rejected: '+str(e)[:160],flush=True)
        with db() as c:token=issue_form_token(c)
        respond(h,shell('<p class="error" role="alert">'+escape(str(e))+'</p>'+form(d if d.get('action')=='create' else None,token)+inbox()),400)
        return True

def support_allowed(c,u):
    return bool(u and u.get('active',1) and not u.get('deleted') and not u.get('must_change') and not u.get('must_complete_profile') and c.execute(
        'SELECT 1 FROM website_support_access a JOIN users p ON p.id=a.user_id WHERE a.user_id=? AND p.active=1 AND p.deleted=0',(u['id'],)).fetchone())
def manager_allowed(u,levels):
    return audit_purge.allowed(u,levels)
def staff_name(u):
    return u.get('display_name') or u.get('fivem') or u.get('username') or 'Support Staff'
def release_ineligible(c):
    c.execute("""UPDATE contact_tickets SET staff_account=NULL,assignee='',status='Open'
       WHERE staff_account IS NOT NULL AND status<>'Closed' AND NOT EXISTS(
       SELECT 1 FROM website_support_access a JOIN users p ON p.id=a.user_id
       WHERE a.user_id=contact_tickets.staff_account AND p.active=1 AND p.deleted=0)""")
def state(c,u,levels):
    allowed=support_allowed(c,u);manage=manager_allowed(u,levels)
    out={'allowed':allowed,'manage':manage}
    if manage:
        out['accounts']=[dict(r) for r in c.execute("""SELECT p.id,p.username,p.display_name,p.rank,p.active,
          CASE WHEN a.user_id IS NULL THEN 0 ELSE 1 END AS support
          FROM users p LEFT JOIN website_support_access a ON a.user_id=p.id WHERE p.deleted=0 ORDER BY p.username COLLATE NOCASE""")]
    if allowed:
        # Explicit field selection: never disclose private support keys, hashes or old Discord delivery metadata.
        records=[dict(r) for r in c.execute("""SELECT t.id,t.name,t.category,t.subject,t.message,t.created,
          t.status,t.staff_account,coalesce(nullif(p.display_name,''),p.username,'') AS staff_name
          FROM contact_tickets t LEFT JOIN users p ON p.id=t.staff_account WHERE t.status<>'Closed' ORDER BY t.id DESC""")]
        by_id={r['id']:r for r in records}
        for r in records:r['replies']=[]
        for r in c.execute("""SELECT m.ticket_id,m.author,m.message,m.created,m.origin FROM contact_replies m
          JOIN contact_tickets t ON t.id=m.ticket_id WHERE t.status<>'Closed' ORDER BY m.created,m.rowid"""):
            if r['ticket_id'] in by_id:by_id[r['ticket_id']]['replies'].append(dict(r))
        out['tickets']=records
    return out
def action(c,u,d,action,levels,require,audit,now):
    # The portal's general IntegrityError handler assumes account creation.
    # Keep support failures specific and roll back every write in this action.
    c.execute('SAVEPOINT website_support_action')
    try:
        result=_action(c,u,d,action,levels,require,audit,now)
        c.execute('RELEASE SAVEPOINT website_support_action')
        return result
    except BaseException as exc:
        c.execute('ROLLBACK TO SAVEPOINT website_support_action')
        c.execute('RELEASE SAVEPOINT website_support_action')
        if isinstance(exc,sqlite3.IntegrityError):
            print('[MDPD] Support action '+action+' blocked by '+getattr(exc,'sqlite_errorname','database constraint'),flush=True)
            require(False,'The support request could not be saved because of a related database record. No tickets were changed. Refresh and try again.',409)
        raise
def _action(c,u,d,action,levels,require,audit,now):
    if action=='support-read':
        require(support_allowed(c,u) or manager_allowed(u,levels),'Support access required.',403)
        release_ineligible(c)
        return state(c,u,levels)
    if action=='support-access':
        require(manager_allowed(u,levels),'Police Commander+ required.',403)
        try:uid=int(d.get('id',''))
        except (TypeError,ValueError):uid=0
        require(uid>0 and d.get('enabled') in ('yes','no'),'Invalid support access request.',400)
        target=c.execute('SELECT id,username,active,deleted FROM users WHERE id=?',(uid,)).fetchone()
        require(target is not None and not target['deleted'],'Account not found.',404)
        if d['enabled']=='yes':
            require(bool(target['active']),'Enable the account before granting support access.',400)
            c.execute('INSERT OR IGNORE INTO website_support_access VALUES(?,?,?)',(uid,u['id'],int(time.time())))
        else:
            c.execute('DELETE FROM website_support_access WHERE user_id=?',(uid,))
            release_ineligible(c)
        audit(c,u,'Support access '+('granted' if d['enabled']=='yes' else 'revoked'),target['username'])
        return
    require(support_allowed(c,u),'Website Support tag required.',403)
    if action=='support-clean':
        require(manager_allowed(u,levels),'Police Commander+ and Support tag required.',403)
        require(d.get('confirm')=='DELETE','Confirm permanent deletion of the selected tickets.',400)
        raw=d.get('ids','')
        require(isinstance(raw,str) and re.fullmatch(r'[1-9][0-9]{0,11}(?:,[1-9][0-9]{0,11}){0,99}',raw) is not None,'Select 1–100 ticket numbers.',400)
        ids=list(dict.fromkeys(map(int,raw.split(','))))
        release_ineligible(c)
        placeholders=','.join('?' for _ in ids)
        found=[r[0] for r in c.execute('SELECT id FROM contact_tickets WHERE id IN ('+placeholders+')',ids)]
        for rid in found:delete_ticket(c,rid)
        if found:audit(c,u,'Support tickets cleaned','Deleted '+','.join('MDPD-TKT-'+str(rid) for rid in found))
        return {'deleted_count':len(found),'already_removed':len(ids)-len(found),'deleted_ids':found,'support_desk':state(c,u,levels)}
    try:rid=int(d.get('id',''))
    except (ValueError,TypeError):rid=0
    require(rid>0,'Invalid ticket.',400)
    # Begin a write transaction before reading ownership; prevent simultaneous claims.
    release_ineligible(c)
    row=c.execute("SELECT * FROM contact_tickets WHERE id=? AND status<>'Closed'",(rid,)).fetchone()
    if action in ('support-close','support-delete'):
        require(d.get('confirm')=='yes','Confirm permanent ticket deletion.',400)
        if action=='support-delete':require(manager_allowed(u,levels),'Police Commander+ and Support tag required.',403)
        if row is None:
            return {'deleted_count':0,'already_removed':1,'deleted_ids':[],'support_desk':state(c,u,levels)}
        require(manager_allowed(u,levels) or row['staff_account']==u['id'],'Claim this ticket before deleting it.',403)
        delete_ticket(c,rid)
        audit(c,u,'Support ticket closed and deleted','MDPD-TKT-'+str(rid))
        return {'deleted_count':1,'already_removed':0,'deleted_ids':[rid],'support_desk':state(c,u,levels)}
    require(row is not None,'Ticket is no longer available.',404)
    if action=='support-claim':
        require(row['staff_account'] is None or row['staff_account']==u['id'],'Another staff member already claimed this ticket.',409)
        c.execute("UPDATE contact_tickets SET staff_account=?,status='Claimed',assignee='' WHERE id=?",(u['id'],rid))
        audit(c,u,'Support ticket claimed','MDPD-TKT-'+str(rid));return
    require(row['staff_account']==u['id'],'Claim this ticket before responding or closing.',403)
    if action=='support-reply':
        message=d.get('message','')
        require(isinstance(message,str) and 1<=len(message.strip().encode('utf-16-le'))//2<=3000,'Enter a message (1–3000 characters).',400)
        c.execute("INSERT INTO contact_replies(message_id,ticket_id,author,message,created,origin) VALUES(?,?,?,?,?,'staff')",
          ('staff-'+secrets.token_hex(16),rid,staff_name(u)+' · Support Staff',message.strip(),int(time.time())))
        audit(c,u,'Support ticket reply','MDPD-TKT-'+str(rid));return
    require(False,'Unknown support action.',400)

def delete_ticket(c,rid):
    # Both retired Discord implementations kept child rows with foreign keys to this ticket.
    # Remove only rows owned by this ID; do not disable foreign-key checking or clear whole tables.
    for table in ('contact_replies','contact_channel_notices','contact_staff_dm'):
        if c.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",(table,)).fetchone():
            c.execute('DELETE FROM '+table+' WHERE ticket_id=?',(rid,))
    c.execute('DELETE FROM contact_tickets WHERE id=?',(rid,))
