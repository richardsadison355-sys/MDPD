"""Private roleplay contact tickets with a verified command DM bridge."""
import hashlib,hmac,secrets,time,re
from datetime import datetime,timezone
from html import escape
from urllib.parse import parse_qs
import discord_auth
from mdpd_recruitment import CSS,respond
PATH='/api/mdpd-contact'
GUILD='1577067731960991847'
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
def digest(key):return hashlib.sha256(key.encode()).hexdigest()
def stamp(t):return datetime.fromtimestamp(t,timezone.utc).strftime('%Y-%m-%d %H:%M UTC')
def create(c,d,epoch=None):
    epoch=int(time.time()) if epoch is None else epoch
    def field(k,a,b):
        v=d.get(k,'')
        if not isinstance(v,str) or not a<=len(v.strip())<=b:raise ValueError({'name':'Enter your roleplay name (1–80 characters).','category':'Select an inquiry category.','subject':'Enter a subject (1–100 characters).','message':'Enter a message (1–1400 characters).'}[k])
        return v.strip()
    name=field('name',1,80);category=field('category',1,80);subject=field('subject',1,100);message=field('message',1,1400)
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
    return ('<section class="panel"><h2>Start a support request</h2><p>Complete four short steps. A command staff member receives your complete request in a private Discord message. Save the support key number shown after submitting to read their response.</p><div class="actions"><a class="button" href="#ticket-box">Already have a support key?</a></div><p class="muted">Use your roleplay identity only. Do not include sensitive personal information or real police reports.</p></section>'
      '<form class="contact-wizard" id="contact-wizard" method="post" action="'+PATH+'"><input type="hidden" name="action" value="create"><input type="hidden" name="form_token" value="'+escape(token,quote=True)+'">'
      '<section class="panel contact-progress"><div class="contact-steps"><span>01 · Identity</span><span>02 · Category</span><span>03 · Message</span><span>04 · Review</span></div><p id="contact-progress-label" aria-live="polite">Step 1 of 4</p><progress max="4" value="1" aria-label="Contact form progress"></progress></section>'
      '<section class="panel contact-step" data-contact-step><h2>01 · Your information</h2><p>Tell us who is contacting the department. A personnel account is not required.</p><label for="contact-name">Roleplay / Discord display name</label><input id="contact-name" name="name" required maxlength="80" value="'+val('name')+'"><div class="trap" aria-hidden="true"><label>Leave blank<input name="website" tabindex="-1" autocomplete="off" data-lpignore="true" data-1p-ignore></label></div></section>'
      '<section class="panel contact-step" data-contact-step><h2>02 · Inquiry details</h2><p>Choose the department support category and a short subject.</p><label for="contact-category">Inquiry category</label><select id="contact-category" name="category" required><option value="">Select category</option>'+''.join('<option'+(' selected' if d.get('category')==x else '')+'>'+escape(x)+'</option>' for x in CATEGORIES)+'</select><label for="contact-subject">Subject</label><input id="contact-subject" name="subject" maxlength="100" required value="'+val('subject')+'"></section>'
      '<section class="panel contact-step" data-contact-step><h2>03 · Your message</h2><p>Explain your question or concern clearly so command can assist you.</p><label for="contact-message">Message</label><textarea id="contact-message" name="message" required maxlength="1400" rows="7">'+val('message')+'</textarea><p class="muted" id="contact-count">0 / 1400 characters</p></section>'
      '<section class="panel contact-step" data-contact-step><h2>04 · Review &amp; submit</h2><dl class="contact-review" id="contact-review"></dl><p>Your request will be sent privately to a verified Captain+ command member through Discord. Their response will appear in My Ticket Box.</p><label class="check"><input type="checkbox" name="certify" value="yes" required> I understand my message will be shared privately with authorized command staff through Discord.</label><div class="actions contact-fallback"><button>Submit contact request</button></div></section>'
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
f.elements.message.addEventListener('input',()=>f.querySelector('#contact-count').textContent=f.elements.message.value.length+' / 1400 characters');
back.onclick=()=>{if(i>0)show(i-1,true)};next.onclick=()=>{if(valid(i)&&i<3)show(i+1,true)};
f.addEventListener('submit',e=>{if(i!==3){e.preventDefault();next.click();return;}for(let j=0;j<4;j++){show(j);if(!valid(j)){e.preventDefault();return;}}show(3);submit.disabled=true;submit.textContent='Submitting...';});
f.noValidate=true;f.classList.add('enhanced');f.querySelector('#contact-count').textContent=f.elements.message.value.length+' / 1400 characters';show(0);
})();"""

def refresh(rid,key):
    return '<form method="post" action="'+PATH+'"><input type="hidden" name="action" value="view"><input type="hidden" name="key" value="'+escape(key,quote=True)+'"><div class="actions"><button>Refresh ticket box</button><a class="button" href="'+PATH+'">Return to Contact Us</a></div></form>'
def ticket(c,row,key,new=False):
    rid=row['id'];replies=c.execute('SELECT author,message,created FROM contact_replies WHERE ticket_id=? ORDER BY created,message_id',(rid,)).fetchall()
    status='Replied' if replies else ('Awaiting command response' if row['notice'] else 'Queued for command delivery')
    body='<section class="panel"><small>PRIVATE TICKET BOX</small><h2>MDPD-TKT-'+str(rid)+'</h2><p><strong>'+status+'</strong></p>'
    if new:body+='<section class="ticket-receipt"><h3>Request successfully submitted</h3><p>Your private support key number is ready. Save it before leaving this page. Staff never receive this key.</p><label for="ticket-access-key">Private support key number</label><input id="ticket-access-key" class="ticket-key" readonly value="'+escape(key,quote=True)+'"><div class="actions"><button type="button" data-copy-ticket-key>Copy support key</button></div><p class="muted">Use only this number in the support inbox to read your messages. Anyone with the key can access this ticket. Lost keys cannot be recovered.</p></section>'
    body+='<h3>'+escape(row['subject'])+'</h3><p class="muted">'+escape(row['category'])+' · '+stamp(row['created'])+'</p><p class="ticket-message">'+escape(row['message'])+'</p></section><section class="panel"><h2>Command responses</h2>'
    for r in replies:body+='<article class="ticket-reply"><strong>'+escape(r['author'])+'</strong><p class="muted">'+stamp(r['created'])+'</p><p class="ticket-message">'+escape(r['message'])+'</p></article>'
    if not replies:body+='<p>No responses yet. Refresh this page to check for replies.</p>'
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
        if not 0<n<=16000 or h.headers.get('Content-Type','').split(';')[0].strip().lower()!='application/x-www-form-urlencoded':raise ValueError('Invalid request.')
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
def command_account(c,uid,levels):
    if discord_auth.config()['GUILD_ID']!=GUILD:return None
    # Verify the real Discord membership and mapped rank for every DM and reply.
    # Website password/profile onboarding is separate from Discord command authority.
    member=discord_auth.member(uid,fresh=True)
    if member.get('user',{}).get('bot'):return None
    rank=discord_auth.rank_for(member,levels,c)
    minimum=levels.get('Captain',5)
    if levels.get(rank,-1)<minimum:return None
    row=c.execute('SELECT u.* FROM users u JOIN discord_links l ON l.user_id=u.id WHERE l.discord_id=?',(uid,)).fetchone()
    if row:
        u=dict(row)
        if not u.get('active') or u.get('deleted'):return None
        return {'rank':rank,'display_name':u.get('display_name') or u.get('fivem') or member.get('nick') or member.get('user',{}).get('username') or 'Command Staff'}
    # A genuine server command member without a website account is still eligible
    # for this Discord-only ticket workflow. No new portal permissions are granted.
    return {'rank':rank,'display_name':member.get('nick') or member.get('user',{}).get('global_name') or member.get('user',{}).get('username') or 'Command Staff'}
def discord_candidates(db,levels):
    if discord_auth.config()['GUILD_ID']!=GUILD:return
    with db() as c:roles=discord_auth.mapping(levels,c=c)
    command_roles={rid for rid,rank in roles.items() if levels.get(rank,-1)>=levels.get('Captain',5)}
    if not command_roles:return
    after='0'
    for _ in range(10):
        members=discord_auth.bot(discord_auth.guild_path()+'/members?limit=1000&after='+after)
        if not isinstance(members,list) or not members:return
        for m in members:
            uid=m.get('user',{}).get('id')
            if discord_auth.snow(uid) and not m.get('pending') and not m.get('user',{}).get('bot') and command_roles.intersection(m.get('roles',[])):yield uid
        if len(members)<1000:return
        last=str(max(int(m['user']['id']) for m in members))
        if int(last)<=int(after):return
        after=last
def candidate_order(db,levels,linked):
    seen=set()
    for uid in linked:
        if uid not in seen:seen.add(uid);yield uid
    try:
        for uid in discord_candidates(db,levels):
            if uid not in seen:seen.add(uid);yield uid
    except discord_auth.DiscordError:
        print('[MDPD] Contact staff discovery unavailable; queued ticket will retry.',flush=True)
def send_one(db,levels,epoch):
    with db() as c:
        row=c.execute("SELECT * FROM contact_tickets WHERE notice='' AND next_attempt<=? ORDER BY id LIMIT 1",(epoch,)).fetchone()
        if not row:return
        row=dict(row);rid=row['id']
        if c.execute("UPDATE contact_tickets SET next_attempt=? WHERE id=? AND notice='' AND next_attempt<=?",(epoch+180,rid,epoch)).rowcount!=1:return
        candidates=[r[0] for r in c.execute("""SELECT l.discord_id FROM discord_links l JOIN users u ON u.id=l.user_id
          WHERE u.active=1 AND u.deleted=0 AND u.level>=? ORDER BY
          (SELECT count(*) FROM contact_tickets t WHERE t.assignee=l.discord_id AND t.status='Delivered'),u.id""",(levels.get('Captain',5),))]
    if row['assignee'] and row['assignee'] in candidates:candidates.remove(row['assignee']);candidates.insert(0,row['assignee'])
    for uid in candidate_order(db,levels,candidates):
        try:
            with db() as c:u=command_account(c,uid,levels)
            if not u:continue
            channel=discord_auth.bot('/users/@me/channels',method='POST',data={'recipient_id':uid})
            cid=channel.get('id')
            if not discord_auth.snow(cid):continue
            if channel.get('type')!=1 or not channel.get('recipients'):channel=discord_auth.bot('/channels/'+cid)
            if channel.get('type')!=1 or not any(r.get('id')==uid for r in channel.get('recipients',[])):continue
            botid=discord_auth.bot('/users/@me')['id'];footer='MDPD contact ticket '+str(rid)
            with db() as c:c.execute("UPDATE contact_tickets SET assignee=?,channel=? WHERE id=? AND notice=''",(uid,cid,rid))
            prior=discord_auth.bot('/channels/'+cid+'/messages?limit=50')
            receipt=next((m for m in prior if m.get('author',{}).get('id')==botid and any(e.get('footer',{}).get('text')==footer for e in m.get('embeds',[]))),None)
            if receipt is None:
                desc='**Requester:** '+row['name']+'\n**Category:** '+row['category']+'\n**Subject:** '+row['subject']+'\n\n**Complete message:**\n'+row['message']
                receipt=discord_auth.bot('/channels/'+cid+'/messages',method='POST',data={'allowed_mentions':{'parse':[]},'nonce':digest('contact:'+str(rid)+':'+uid)[:24],'enforce_nonce':True,'embeds':[{'title':'MDPD-TKT-'+str(rid)+' | Contact request','description':desc,'color':0x174a35,'fields':[{'name':'How to respond','value':'No website login required. Type -reply followed by your response in this DM. If you have multiple unanswered tickets, use -reply MDPD-TKT-'+str(rid)+' followed by your message, or use Discord Reply on this exact message. Only send information suitable for the requester.'}],'footer':{'text':footer}}]})
            mid=receipt.get('id')
            if not discord_auth.snow(mid):continue
            with db() as c:c.execute("UPDATE contact_tickets SET notice=?,cursor=?,status='Delivered',next_attempt=? WHERE id=? AND notice=''",(mid,mid,epoch+20,rid))
            print('[MDPD] Contact ticket DM delivered: '+str(rid),flush=True);return
        except discord_auth.DiscordError:continue
    print('[MDPD] Contact ticket '+str(rid)+' remains queued: no verified Captain+ DM destination available; retry scheduled.',flush=True)
def accept_reply(c,row,m,u,epoch):
    if m.get('author',{}).get('id')!=row['assignee'] or m.get('author',{}).get('bot'):return False
    ref=m.get('message_reference') or {}
    if ref.get('message_id')!=row['notice'] or ref.get('channel_id',row['channel'])!=row['channel']:return False
    content=m.get('content','');mid=m.get('id')
    if not discord_auth.snow(mid) or not isinstance(content,str) or not content.strip() or len(content)>2000:return False
    author=(u.get('display_name') or u.get('fivem') or 'Command Staff')+' · '+u['rank']
    return c.execute('INSERT OR IGNORE INTO contact_replies VALUES(?,?,?,?,?)',(mid,row['id'],author,content.strip(),epoch)).rowcount==1
def route_command(c,row,m,u,epoch):
    content=m.get('content','')
    if not isinstance(content,str) or not re.match(r'^-reply(?:\s|$)',content,re.I):return None
    mid=m.get('id');uid=m.get('author',{}).get('id')
    if uid!=row['assignee'] or m.get('author',{}).get('bot') or not discord_auth.snow(mid):return None
    if c.execute('SELECT 1 FROM contact_commands WHERE message_id=?',(mid,)).fetchone():return None
    # Only tickets assigned to this verified command member in this DM, already delivered at the time of the command.
    eligible=[dict(t) for t in c.execute("""SELECT * FROM contact_tickets WHERE assignee=? AND channel=? AND notice<>''
        AND CAST(notice AS INTEGER)<CAST(? AS INTEGER) AND created>? ORDER BY id""",(uid,row['channel'],mid,epoch-30*86400))]
    text=content[6:].strip();explicit=re.match(r'^MDPD-TKT-([0-9]{1,12})(?:\s+|$)',text,re.I)
    ref=m.get('message_reference') or {};chosen=None
    if explicit:
        chosen=next((t for t in eligible if t['id']==int(explicit.group(1))),None);text=text[explicit.end():].strip()
        if ref.get('message_id') and (not chosen or ref['message_id']!=chosen['notice']):chosen=None
    elif ref.get('message_id'):
        chosen=next((t for t in eligible if t['notice']==ref['message_id'] and ref.get('channel_id',row['channel'])==row['channel']),None)
    else:
        # Evaluate unanswered status as of the Discord message, not the current poll order.
        pending=[t for t in eligible if not c.execute('SELECT 1 FROM contact_replies WHERE ticket_id=? AND CAST(message_id AS INTEGER)<CAST(? AS INTEGER)',(t['id'],mid)).fetchone()]
        if len(pending)==1:chosen=pending[0]
        elif not pending and len(eligible)==1:chosen=eligible[0]
    if chosen and text and len(text)<=2000:
        normalized={**m,'content':text,'message_reference':{'message_id':chosen['notice'],'channel_id':chosen['channel']}}
        accepted=accept_reply(c,chosen,normalized,u,epoch)
        result=('Reply delivered to MDPD-TKT-'+str(chosen['id'])+'.') if accepted else 'This reply was already recorded.'
    else:
        refs=', '.join('MDPD-TKT-'+str(t['id']) for t in eligible[:12])
        result='No reply sent. Use -reply MDPD-TKT-123 your message with your assigned ticket reference, or reply to the original bot message. '+('Available: '+refs if refs else 'No eligible assigned ticket.')
    c.execute('INSERT OR IGNORE INTO contact_commands VALUES(?,?)',(mid,result))
    return result
def poll_one(db,levels,epoch):
    with db() as c:
        raw=c.execute("SELECT * FROM contact_tickets WHERE notice<>'' AND next_attempt<=? AND created>? ORDER BY next_attempt,id LIMIT 1",(epoch,epoch-30*86400)).fetchone()
        if not raw:return
        row=dict(raw)
        if c.execute('UPDATE contact_tickets SET next_attempt=? WHERE id=? AND next_attempt<=?',(epoch+60,row['id'],epoch)).rowcount!=1:return
        u=command_account(c,row['assignee'],levels)
    if not u:return
    base='/channels/'+row['channel']+'/messages';cursor=int(row['cursor'] or row['notice'])
    # Fetch backwards from latest messages until reaching the previous durable cursor.
    messages=[];before='';complete=False
    for _ in range(10):
        batch=discord_auth.bot(base+'?limit=100'+('&before='+before if before else ''))
        if not batch:complete=True;break
        messages.extend(m for m in batch if int(m['id'])>cursor)
        if len(batch)<100 or min(int(m['id']) for m in batch)<=cursor:complete=True;break
        before=str(min(int(m['id']) for m in batch))
    if not complete:return
    acknowledgments=[]
    with db() as c:
        for m in sorted(messages,key=lambda m:int(m['id'])):
            content=m.get('content','')
            if isinstance(content,str) and re.match(r'^-reply(?:\s|$)',content,re.I):
                result=route_command(c,row,m,u,epoch)
                if result:acknowledgments.append(result)
            else:
                ref=m.get('message_reference') or {}
                target=c.execute("SELECT * FROM contact_tickets WHERE assignee=? AND channel=? AND notice=? AND notice<>'' AND created>?",(row['assignee'],row['channel'],ref.get('message_id',''),epoch-30*86400)).fetchone()
                if target:accept_reply(c,dict(target),m,u,epoch)
        if messages:c.execute('UPDATE contact_tickets SET cursor=? WHERE id=?',(str(max(int(m['id']) for m in messages)),row['id']))
    for result in acknowledgments:
        try:discord_auth.bot(base,method='POST',data={'content':result,'allowed_mentions':{'parse':[]}})
        except discord_auth.DiscordError:pass
def worker(db,levels):
    while True:
        try:send_one(db,levels,int(time.time()));poll_one(db,levels,int(time.time()))
        except Exception as e:print('[MDPD] Contact ticket worker retry: '+type(e).__name__,flush=True)
        time.sleep(15)
