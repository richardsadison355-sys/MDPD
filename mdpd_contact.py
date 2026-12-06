"""Private roleplay contact tickets with a verified command DM bridge."""
import hashlib,hmac,secrets,time,re
from datetime import datetime,timezone
from html import escape
from urllib.parse import parse_qs
import discord_auth
from mdpd_recruitment import CSS,respond
PATH='/api/mdpd-contact'
SUPPORT_CHANNEL='1579275317472919625'
SUPPORT_STAFF={'739984191122440334':'A. Richards','1395665013380747376':'J. Prince'}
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
    # Keep legacy DM records and ticket history; use a separate channel delivery ledger.
    c.execute("""CREATE TABLE IF NOT EXISTS contact_channel_notices(
       ticket_id INTEGER PRIMARY KEY REFERENCES contact_tickets(id), notice TEXT NOT NULL DEFAULT '',
       next_send INTEGER NOT NULL DEFAULT 0, synced TEXT NOT NULL DEFAULT '', next_sync INTEGER NOT NULL DEFAULT 0)""")
    c.execute("CREATE TABLE IF NOT EXISTS contact_channel_cursor(id INTEGER PRIMARY KEY CHECK(id=1), cursor TEXT NOT NULL)")
    columns={r[1] for r in c.execute("PRAGMA table_info(contact_channel_notices)")}
    for name,definition in (("channel_id","TEXT NOT NULL DEFAULT ''"),("cursor","TEXT NOT NULL DEFAULT ''"),("next_poll","INTEGER NOT NULL DEFAULT 0")):
        if name not in columns:c.execute("ALTER TABLE contact_channel_notices ADD COLUMN "+name+" "+definition)
    # Existing delivered notices remain in the legacy channel. New requests get their own channels.
    c.execute("UPDATE contact_channel_notices SET channel_id=? WHERE notice<>'' AND channel_id=''",(SUPPORT_CHANNEL,))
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
    rid=c.execute('INSERT INTO contact_tickets(key_hash,name,category,subject,message,created) VALUES(?,?,?,?,?,?)',(digest(key),name,category,subject,message,epoch)).lastrowid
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
    return '<section class="panel" id="ticket-box"><small>PRIVATE SUPPORT INBOX</small><h2>Check your messages</h2><p>Enter the private support key you received when you submitted your request. No account, ticket reference or Discord login is required.</p><form method="post" action="'+PATH+'"><input type="hidden" name="action" value="view"><label for="support-key">Support key number</label><input id="support-key" name="key" required maxlength="64" type="password" autocomplete="off" autocapitalize="none" spellcheck="false" placeholder="Enter your private support key"><p class="muted">Keep this key private. Older access keys still work.</p><div class="actions"><button type="submit">View my messages</button></div></form></section>'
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
    return ('<section class="panel"><h2>Start a support request</h2><p>Complete four short steps. The designated command support team receives your complete request in a restricted Discord support channel. Save the support key number shown after submitting to read their response.</p><div class="actions"><a class="button" href="#ticket-box">Already have a support key?</a></div><p class="muted">Use your roleplay identity only. Do not include sensitive personal information or real police reports.</p></section>'
      '<form class="contact-wizard" id="contact-wizard" method="post" action="'+PATH+'"><input type="hidden" name="action" value="create"><input type="hidden" name="form_token" value="'+escape(token,quote=True)+'">'
      '<section class="panel contact-progress"><div class="contact-steps"><span>01 · Identity</span><span>02 · Category</span><span>03 · Message</span><span>04 · Review</span></div><p id="contact-progress-label" aria-live="polite">Step 1 of 4</p><progress max="4" value="1" aria-label="Contact form progress"></progress></section>'
      '<section class="panel contact-step" data-contact-step><h2>01 · Your information</h2><p>Tell us who is contacting the department. A personnel account is not required.</p><label for="contact-name">Roleplay / Discord display name</label><input id="contact-name" name="name" required maxlength="80" value="'+val('name')+'"><div class="trap" aria-hidden="true"><label>Leave blank<input name="website" tabindex="-1" autocomplete="off" data-lpignore="true" data-1p-ignore></label></div></section>'
      '<section class="panel contact-step" data-contact-step><h2>02 · Inquiry details</h2><p>Choose the department support category and a short subject.</p><label for="contact-category">Inquiry category</label><select id="contact-category" name="category" required><option value="">Select category</option>'+''.join('<option'+(' selected' if d.get('category')==x else '')+'>'+escape(x)+'</option>' for x in CATEGORIES)+'</select><label for="contact-subject">Subject</label><input id="contact-subject" name="subject" maxlength="100" required value="'+val('subject')+'"></section>'
      '<section class="panel contact-step" data-contact-step><h2>03 · Your message</h2><p>Explain your question or concern clearly so command can assist you.</p><label for="contact-message">Message</label><textarea id="contact-message" name="message" required maxlength="3000" rows="10">'+val('message')+'</textarea><p class="muted" id="contact-count">0 / 3000 characters</p></section>'
      '<section class="panel contact-step" data-contact-step><h2>04 · Review &amp; submit</h2><dl class="contact-review" id="contact-review"></dl><p>Your request will be sent privately to the designated command support team through the restricted Discord support channel. One staff member will claim it and respond in My Ticket Box.</p><label class="check"><input type="checkbox" name="certify" value="yes" required> I understand my message will be shared privately with authorized command staff through Discord.</label><div class="actions contact-fallback"><button>Submit contact request</button></div></section>'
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
    rid=row['id'];replies=c.execute('SELECT author,message,created FROM contact_replies WHERE ticket_id=? ORDER BY created,message_id',(rid,)).fetchall()
    status='Closed' if row['status']=='Closed' else ('Replied' if replies else ('Claimed by '+SUPPORT_STAFF.get(row['assignee'],'Command Staff') if row['status']=='Claimed' else ('Awaiting command response' if row['status']=='Delivered' else 'Queued for command delivery')))
    body='<section class="panel"><small>PRIVATE TICKET BOX</small><h2>MDPD-TKT-'+str(rid)+'</h2><p><strong>'+status+'</strong></p>'
    if new:body+='<section class="ticket-receipt"><h3>Request successfully submitted</h3><p>Your private support key number is ready. Save it before leaving this page. Staff never receive this key.</p><label for="ticket-access-key">Private support key number</label><input id="ticket-access-key" class="ticket-key" readonly value="'+escape(key,quote=True)+'"><div class="actions"><button type="button" data-copy-ticket-key>Copy support key</button></div><p class="muted">Use only this number in the support inbox to read your messages. Anyone with the key can access this ticket. Lost keys cannot be recovered.</p></section>'
    body+='<h3>'+escape(row['subject'])+'</h3><p class="muted">'+escape(row['category'])+' · '+stamp(row['created'])+'</p><p class="ticket-message">'+escape(row['message'])+'</p></section><section class="panel"><h2>Command responses</h2>'
    for r in replies:body+='<article class="ticket-reply"><strong>'+escape(r['author'])+'</strong><p class="muted">'+stamp(r['created'])+'</p><p class="ticket-message">'+escape(r['message'])+'</p></article>'
    if row['status']=='Closed':body+='<p>This ticket is closed. Your original request and responses remain available using your private key.</p>'
    elif not replies:body+='<p>No responses yet. Refresh this page to check for replies.</p>'
    return shell(body+refresh(rid,key)+'</section>')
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
def channel_context():
    ch=discord_auth.bot('/channels/'+SUPPORT_CHANNEL)
    guild=ch.get('guild_id','')
    if ch.get('id')!=SUPPORT_CHANNEL or ch.get('type')!=0 or not discord_auth.snow(guild):
        raise discord_auth.DiscordError('Support destination must be the designated server text channel.')
    # Do not publish private contact content into a channel visible to @everyone.
    everyone=next((p for p in ch.get('permission_overwrites',[]) if p.get('id')==guild and p.get('type')==0),{})
    if not int(everyone.get('deny','0'))&1024 or int(everyone.get('allow','0'))&1024:
        raise discord_auth.DiscordError('Support channel must explicitly deny View Channel to @everyone.')
    return guild
def authorized(uid,guild):
    if uid not in SUPPORT_STAFF:return False
    m=discord_auth.bot('/guilds/'+guild+'/members/'+uid,missing=True)
    return bool(m and m.get('user',{}).get('id')==uid and not m.get('user',{}).get('bot') and not m.get('pending'))
def label(rid):return 'MDPD-TKT-'+str(rid)
def post(content,nonce,cid=SUPPORT_CHANNEL):
    return discord_auth.bot('/channels/'+cid+'/messages',method='POST',data={'content':content,'allowed_mentions':{'parse':[]},'nonce':digest(nonce)[:24],'enforce_nonce':True})
def desired(row):
    return row['status']+':'+row['assignee'] if row['status'] in ('Claimed','Closed') else 'open'
def embed(row,uid=None):
    rid=row['id'];owner=SUPPORT_STAFF.get(row['assignee'],'Command Staff');state=row['status']
    desc='**Requester:** '+row['name']+'\n**Category:** '+row['category']+'\n**Subject:** '+row['subject']+'\n\n**Complete message:**\n'+row['message']
    # Discord embed limit is 4096 UTF-16 units. Split astral-heavy input if needed.
    cmd='Use -claim ticket to take ownership. After claiming, use -reply Your message or -close. If multiple tickets are available, include '+label(rid)+' or reply to this notice.'
    status='Available to claim'
    if state=='Claimed':status='Claimed by '+owner;cmd='Only '+owner+' may use -reply or -close. Specify '+label(rid)+' when needed.'
    elif state=='Closed':status='Closed by '+owner;cmd='Closed. The visitor can still read the saved conversation.'
    return {'title':'Support Ticket | '+label(rid),'description':desc,'color':0x6b7280 if state=='Closed' else (0xd4af52 if state=='Claimed' else 0x174a35),'fields':[{'name':'Status','value':status},{'name':'Staff commands','value':cmd}],'footer':{'text':'MDPD contact ticket '+str(rid)}}
def embeds(row):
    e=embed(row);desc=e['description']
    if len(desc.encode('utf-16-le'))//2<=4096:return [e]
    # Browser maxlength counts UTF-16; for non-browser requests preserve the full message in multiple embeds.
    chunks=[];part='';units=0
    for ch in desc:
        n=2 if ord(ch)>65535 else 1
        if units+n>3000:chunks.append(part);part='';units=0
        part+=ch;units+=n
    if part:chunks.append(part)
    e['description']=chunks[0]
    # Discord limits total embed text to 6000 units; validate browser-equivalent length on input.
    return [e]+[{'description':x} for x in chunks[1:]]
def seed(db):
    with db() as c:c.execute("INSERT OR IGNORE INTO contact_channel_notices(ticket_id) SELECT id FROM contact_tickets WHERE status<>'Closed'")
WEBSITE_CATEGORY='MDPD | Website Tickets'
def ticket_overwrites(guild,botid):
    # Explicit member-only access; no anonymous visitor can be granted Discord membership.
    staff_allow=str(1024|2048|65536|16384|32768)
    bot_allow=str(int(staff_allow)|16)
    return [{'id':guild,'type':0,'allow':'0','deny':'1024'}]+[
        {'id':uid,'type':1,'allow':bot_allow if uid==botid else staff_allow,'deny':'0'}
        for uid in sorted(set(SUPPORT_STAFF)|{botid})]
def verify_private(ch,guild,botid,typ=0):
    if ch.get('type')!=typ or ch.get('guild_id',guild)!=guild or not discord_auth.snow(ch.get('id')):
        raise discord_auth.DiscordError('Invalid website support channel.')
    expected={p['id']:p for p in ticket_overwrites(guild,botid)}
    actual=ch.get('permission_overwrites',[])
    if len(actual)!=len(expected) or any(p.get('id') not in expected or p.get('type')!=expected[p['id']]['type'] or int(p.get('allow','0'))!=int(expected[p['id']]['allow']) or int(p.get('deny','0'))!=int(expected[p['id']]['deny']) for p in actual) or len({p.get('id') for p in actual})!=len(expected):
        raise discord_auth.DiscordError('Website ticket channel permissions do not match the private staff policy.')
def ensure_ticket_channel(guild,botid,rid,saved=''):
    name='support-ticket-'+str(rid).zfill(4)
    topic='MDPD website contact '+label(rid)
    if saved:
        ch=discord_auth.bot('/channels/'+saved)
        verify_private(ch,guild,botid)
        if ch.get('topic')!=topic:raise discord_auth.DiscordError('Website ticket channel reference mismatch.')
        return saved
    path='/guilds/'+guild+'/channels'
    channels=discord_auth.bot(path)
    matches=[ch for ch in channels if ch.get('topic')==topic and ch.get('type')==0]
    if len(matches)>1:raise discord_auth.DiscordError('Duplicate website ticket channels require staff review.')
    if matches:
        ch=matches[0];verify_private(ch,guild,botid);return ch['id']
    categories=[ch for ch in channels if ch.get('type')==4 and (ch.get('name')==WEBSITE_CATEGORY or re.fullmatch(re.escape(WEBSITE_CATEGORY)+r' [0-9]+',ch.get('name','')))]
    category=next((ch for ch in categories if sum(c.get('parent_id')==ch['id'] for c in channels)<50),None)
    overwrites=ticket_overwrites(guild,botid)
    if category is None:
        names={ch['name'] for ch in categories};catname=WEBSITE_CATEGORY;n=2
        while catname in names:catname=WEBSITE_CATEGORY+' '+str(n);n+=1
        category=discord_auth.bot(path,method='POST',data={'name':catname,'type':4,'permission_overwrites':overwrites})
    verify_private(category,guild,botid,4)
    ch=discord_auth.bot(path,method='POST',data={'name':name,'type':0,'parent_id':category['id'],'topic':topic,'permission_overwrites':overwrites})
    verify_private(ch,guild,botid)
    if ch.get('topic')!=topic:raise discord_auth.DiscordError('Website ticket channel reference mismatch.')
    return ch['id']
def send_one(db,levels,epoch):
    seed(db)
    with db() as c:
        raw=c.execute("""SELECT t.*,d.channel_id AS delivery_channel FROM contact_channel_notices d JOIN contact_tickets t ON t.id=d.ticket_id
           WHERE d.notice='' AND d.next_send<=? AND t.status<>'Closed' ORDER BY d.next_send,t.id LIMIT 1""",(epoch,)).fetchone()
        if not raw:return
        row=dict(raw);rid=row['id']
        if c.execute("UPDATE contact_channel_notices SET next_send=? WHERE ticket_id=? AND notice='' AND next_send<=?",(epoch+90,rid,epoch)).rowcount!=1:return
    try:
        guild=channel_context()
        botid=discord_auth.bot('/users/@me')['id'];footer='MDPD contact ticket '+str(rid)
        cid=ensure_ticket_channel(guild,botid,rid,row['delivery_channel'])
        with db() as c:c.execute("UPDATE contact_channel_notices SET channel_id=? WHERE ticket_id=? AND notice=''",(cid,rid))
        base='/channels/'+cid+'/messages'
        prior=discord_auth.bot(base+'?limit=100')
        receipt=next((m for m in prior if m.get('author',{}).get('id')==botid and any(e.get('footer',{}).get('text')==footer for e in m.get('embeds',[]))),None)
        recovered=receipt is not None
        if not recovered:receipt=discord_auth.bot(base,method='POST',data={'allowed_mentions':{'parse':[]},'nonce':digest('support-channel:'+str(rid))[:24],'enforce_nonce':True,'embeds':embeds(row)})
        mid=receipt.get('id')
        if not discord_auth.snow(mid):raise discord_auth.DiscordError('Support channel message receipt missing.')
        with db() as c:
            c.execute("UPDATE contact_channel_notices SET notice=?,synced=? WHERE ticket_id=? AND notice=''",(mid,'' if recovered else desired(row),rid))
            c.execute("UPDATE contact_tickets SET status='Delivered' WHERE id=? AND status='Queued'",(rid,))
            c.execute("UPDATE contact_channel_notices SET cursor=? WHERE ticket_id=? AND cursor=''",(mid,rid))
        print('[MDPD] Support channel delivered: '+label(rid),flush=True)
    except discord_auth.DiscordError as e:print('[MDPD] Support channel delivery blocked: '+str(e)[:180]+'; retry scheduled.',flush=True)
def route_command(c,uid,cid,m,epoch):
    mid=m.get('id');content=m.get('content','');author=m.get('author',{})
    if uid not in SUPPORT_STAFF or author.get('id')!=uid or author.get('bot') or not discord_auth.snow(mid) or not isinstance(content,str):return None
    content=re.sub(r'^<@!?[0-9]+>\s+','',content)
    match=re.match(r'^-(claim|reply|close)(?:\s+|$)',content,re.I)
    if not match:return None
    if c.execute('SELECT 1 FROM contact_commands WHERE message_id=?',(mid,)).fetchone():return None
    cmd=match.group(1).lower();rest=content[match.end():].strip()
    if cmd=='claim' and re.match(r'^ticket(?:\s|$)',rest,re.I):rest=rest[6:].strip()
    explicit=re.match(r'^MDPD-TKT-([0-9]{1,12})(?:\s+|$)',rest,re.I)
    ref=m.get('message_reference') or {}
    eligible=[dict(r) for r in c.execute("""SELECT t.*,d.notice AS dm_notice FROM contact_channel_notices d JOIN contact_tickets t ON t.id=d.ticket_id
       WHERE d.notice<>'' AND d.channel_id=? AND CAST(d.notice AS INTEGER)<CAST(? AS INTEGER)""",(cid,mid))]
    target=None
    if explicit:
        target=next((r for r in eligible if r['id']==int(explicit.group(1))),None);rest=rest[explicit.end():].strip()
        if ref.get('message_id') and (not target or ref['message_id']!=target['dm_notice'] or ref.get('channel_id',cid)!=cid):target=None
    elif ref.get('message_id'):
        target=next((r for r in eligible if r['dm_notice']==ref['message_id'] and ref.get('channel_id',cid)==cid),None)
    else:
        choices=[r for r in eligible if r['status']!='Closed' and ((cmd=='claim' and r['status']!='Claimed') or (r['status']=='Claimed' and r['assignee']==uid))]
        if len(choices)==1:target=choices[0]
    if not target:
        refs=', '.join(label(r['id']) for r in eligible if r['status']!='Closed' and (r['status']!='Claimed' or r['assignee']==uid))
        result='No action taken. Specify the ticket reference or use Discord Reply on the ticket notice. Available: '+(refs[:1000] or 'none')+'. Claim before replying or closing.'
    else:
        rid=target['id'];owner=target['assignee'];name=SUPPORT_STAFF[uid]
        if target['status']=='Closed':result=label(rid)+' is already closed.'
        elif target['status']=='Claimed' and owner!=uid:result=label(rid)+' is claimed by '+SUPPORT_STAFF.get(owner,'another staff member')+'. Only the claiming staff member can respond.'
        elif cmd=='claim' and not rest:
            changed=c.execute("UPDATE contact_tickets SET assignee=?,status='Claimed' WHERE id=? AND status NOT IN ('Claimed','Closed')",(uid,rid)).rowcount
            result=(name+' claimed '+label(rid)+'. The channel will show your ownership. Use -reply or -close.') if changed else ('You already claimed '+label(rid)+'.' if owner==uid else 'Ticket no longer available.')
        elif target['status']!='Claimed' or owner!=uid:result='Claim '+label(rid)+' first using -claim ticket '+label(rid)+'.'
        elif cmd=='reply' and rest and len(rest)<=2000:
            c.execute('INSERT OR IGNORE INTO contact_replies VALUES(?,?,?,?,?)',(mid,rid,name+' · Command Staff',rest,epoch))
            result='Reply delivered to '+label(rid)+'.'
        elif cmd=='close' and not rest:
            c.execute("UPDATE contact_tickets SET status='Closed' WHERE id=? AND status='Claimed' AND assignee=?",(rid,uid))
            result=name+' closed '+label(rid)+'. The visitor retains read-only access to the conversation.'
        else:result='Invalid command. Use -claim ticket, -reply Your message, or -close.'
    c.execute('INSERT INTO contact_commands VALUES(?,?)',(mid,result))
    return result
def poll_one(db,levels,epoch):
    with db() as c:
        row=c.execute("""SELECT d.ticket_id,d.channel_id,d.cursor FROM contact_channel_notices d JOIN contact_tickets t ON t.id=d.ticket_id
            WHERE d.channel_id<>? AND d.channel_id<>'' AND d.notice<>'' AND t.status<>'Closed' AND d.next_poll<=?
            ORDER BY d.next_poll,d.ticket_id LIMIT 1""",(SUPPORT_CHANNEL,epoch)).fetchone()
        if row:
            rid,cid,cursor=row;cursor=int(cursor)
            c.execute('UPDATE contact_channel_notices SET next_poll=? WHERE ticket_id=?',(epoch+10,rid))
        else:rid=None
        legacy=c.execute("SELECT cursor FROM contact_channel_cursor WHERE id=1 AND EXISTS(SELECT 1 FROM contact_channel_notices d JOIN contact_tickets t ON t.id=d.ticket_id WHERE d.channel_id=? AND t.status<>'Closed')",(SUPPORT_CHANNEL,)).fetchone()
    if row:poll_channel(db,epoch,cid,cursor,rid)
    if legacy:poll_channel(db,epoch,SUPPORT_CHANNEL,int(legacy[0]),None)
def poll_channel(db,epoch,cid,cursor,rid):
    guild=channel_context()
    if rid is not None:
        botid=discord_auth.bot('/users/@me')['id']
        ensure_ticket_channel(guild,botid,rid,cid)
    base='/channels/'+cid+'/messages';messages=[];before='';complete=False
    for _ in range(10):
        batch=discord_auth.bot(base+'?limit=100'+('&before='+before if before else ''))
        if not batch:complete=True;break
        messages.extend(m for m in batch if int(m['id'])>cursor)
        if len(batch)<100 or min(int(m['id']) for m in batch)<=cursor:complete=True;break
        before=str(min(int(m['id']) for m in batch))
    if not complete:return
    valid=set()
    for uid in {m.get('author',{}).get('id') for m in messages if not m.get('author',{}).get('bot')}:
        if authorized(uid,guild):valid.add(uid)
    acks=[]
    with db() as c:
        c.execute('BEGIN IMMEDIATE')
        for m in sorted(messages,key=lambda m:int(m['id'])):
            uid=m.get('author',{}).get('id')
            if uid not in valid:continue
            result=route_command(c,uid,cid,m,epoch)
            if result:acks.append((m['id'],result))
        if messages:
            newest=str(max(int(m['id']) for m in messages))
            if rid is None:c.execute('UPDATE contact_channel_cursor SET cursor=? WHERE id=1 AND CAST(cursor AS INTEGER)<CAST(? AS INTEGER)',(newest,newest))
            else:c.execute('UPDATE contact_channel_notices SET cursor=? WHERE ticket_id=? AND CAST(cursor AS INTEGER)<CAST(? AS INTEGER)',(newest,rid,newest))
    for mid,result in acks:
        try:post(result,'support-channel-ack:'+mid,cid)
        except discord_auth.DiscordError:pass
def sync_one(db,epoch):
    with db() as c:
        raw=c.execute("""SELECT t.*,d.notice AS channel_notice,d.channel_id AS delivery_channel FROM contact_channel_notices d JOIN contact_tickets t ON t.id=d.ticket_id
          WHERE d.notice<>'' AND d.next_sync<=? AND d.synced<>CASE WHEN t.status IN ('Closed','Claimed') THEN t.status||':'||t.assignee ELSE 'open' END
          ORDER BY d.next_sync,t.id LIMIT 1""",(epoch,)).fetchone()
        if not raw:return
        row=dict(raw);rid=row['id'];state=desired(row)
        c.execute('UPDATE contact_channel_notices SET next_sync=? WHERE ticket_id=?',(epoch+60,rid))
    try:
        guild=channel_context();cid=row['delivery_channel']
        if cid!=SUPPORT_CHANNEL:
            botid=discord_auth.bot('/users/@me')['id']
            ensure_ticket_channel(guild,botid,rid,cid)
        discord_auth.bot('/channels/'+cid+'/messages/'+row['channel_notice'],method='PATCH',data={'embeds':embeds(row),'allowed_mentions':{'parse':[]}})
        with db() as c:c.execute('UPDATE contact_channel_notices SET synced=? WHERE ticket_id=?',(state,rid))
    except discord_auth.DiscordError as e:print('[MDPD] Support channel status sync retry: '+str(e)[:160],flush=True)
def worker(db,levels):
    while True:
        for action,args in [(send_one,(db,levels)),(poll_one,(db,levels)),(sync_one,(db,))]:
            try:action(*args,int(time.time()))
            except Exception as e:print('[MDPD] Support channel worker '+action.__name__+' retry: '+(str(e)[:160] if isinstance(e,discord_auth.DiscordError) else type(e).__name__),flush=True)
        time.sleep(10)
