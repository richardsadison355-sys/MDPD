"""Publish public release notes using the existing MDPD Discord bot."""
import os,time,json,hashlib,re
from urllib.request import urlopen,Request
import discord_auth
CHANNEL='1579030847477121064'
PORTAL='https://mdpd-production.up.railway.app'
INITIAL='2026-12-06-release-notices'
NOTES=[
('Division recruitment','Officer+ personnel can view all five divisions and apply inside each division. Written applications use two steps, study guides, answer elimination and 20-question forward-only quizzes. Progress is saved; command reviews applications and an approved application unlocks divisional resources.'),
('Divisional policies and forms','Five divisional SOPs now have four structured pages each. Online divisional forms are private to their submitter and authorized command reviewers. The legacy Microsoft Forms application navigation has been removed.'),
('Ride-alongs and activity logs','Authorized FTOs can open a ride-along form using Add Ride Along, submit an evaluation and request the recipient signature. Linked recipients receive a Discord review link. Activity logs are private and routed to command for approval.'),
('Leave of absence','LOA Personnel allows members to request leave and track their own status. LOA Management allows Captain+ command to review requests and record decisions.'),
('Policy library','Captain+ can upload and replace the operational SOP PDF. The signed V2.01 handbook dated 12/5/2026 is ready for command publication; it is not automatically uploaded.'),
('Streamlined navigation','Quick Links, departmental assignments and Google Drive integration have been removed. Existing historical assignment records are preserved.'),
('Release announcements','Successful public website releases now trigger this Discord bot announcement with release information and a portal link.')
]
def release():
    sha=os.environ.get('RAILWAY_GIT_COMMIT_SHA','').strip()
    deploy=os.environ.get('RAILWAY_DEPLOYMENT_ID','').strip()
    if not re.fullmatch(r'[0-9a-f]{40}',sha) or not deploy:return None
    return {'sha':sha,'deployment':deploy}
def marker(h,method,path):
    if method!='GET' or path!='/api/public-release':return False
    h.reply(release() or {},200);return True
def public_live(r):
    try:
        with urlopen(Request(PORTAL+'/api/public-release?check='+r['deployment'],headers={'Cache-Control':'no-cache'}),timeout=10) as f:
            return json.loads(f.read(4096))==r
    except Exception:return False
def init(c):
    c.execute('CREATE TABLE IF NOT EXISTS website_release_announcements (sha TEXT PRIMARY KEY, next_attempt INTEGER NOT NULL DEFAULT 0, message_id TEXT)')
def safe(s):
    return re.sub(r'(?i)(https?://[^\s]+|[A-Za-z0-9_]*TOKEN\s*[:=]\s*[^\s]+|[A-Za-z0-9_]*SECRET\s*[:=]\s*[^\s]+)','[redacted]',s).replace('@','＠')[:1000]
def release_sections(message):
    lines=[line.strip() for line in message.splitlines() if line.strip()]
    if not lines:return [('Release overview','A new website build is available. No detailed release notes were supplied.')]
    # Commit subject is the overview. Optional public-facing body lines use
    # "Heading: explanation", or a plain bullet. No invented changelog entries.
    sections=[('Release overview',safe(lines[0]))]
    for line in lines[1:9]:
        line=re.sub(r'^(?:[-*]\s+|\d+[.)]\s+)','',line)
        if not line:continue
        heading,sep,detail=line.partition(':')
        if sep and 1<=len(heading)<=65 and detail.strip():
            sections.append((safe(heading),safe(detail.strip())))
        else:sections.append(('Update '+str(len(sections)),safe(line)))
    return sections

def payload(r,initial):
    sections=NOTES if initial else release_sections(os.environ.get('RAILWAY_GIT_COMMIT_MESSAGE','').strip())
    intro='**OFFICE OF COMMAND STAFF**\nThe latest personnel portal update is live. Please review the changes before your next shift.'
    blocks=[]
    for i,(heading,detail) in enumerate(sections,1):
        block=f'**{i:02d} | {heading}**\n{detail}'
        if sum(len(b)+3 for b in blocks)+len(block)>3500:
            blocks.append('*Additional changes are available in the release documentation.*')
            break
        blocks.append(block)
    description=intro+'\n\n━━━━━━━━━━━━━━━━━━\n\n'+'\n\n\u200b\n'.join(blocks)+'\n\n━━━━━━━━━━━━━━━━━━\n\n**PERSONNEL PORTAL**\n[Open the MDPD website]('+PORTAL+')'
    return {'content':'@everyone','allowed_mentions':{'parse':['everyone']},'nonce':hashlib.sha256(r['sha'].encode()).hexdigest()[:24],'enforce_nonce':True,'embeds':[{'title':'MDPD | December 5–6, 2026 Release' if initial else 'MDPD | Website Update','description':description,'color':0x174A35,'footer':{'text':'Atlantic Coast RP • Office of Command Staff • '+r['sha'][:10]}}],'components':[{'type':1,'components':[{'type':2,'style':5,'label':'Open MDPD Portal','url':PORTAL}]}]}
def deliver(db,r,now):
    with db() as c:
        init(c)
        c.execute('INSERT OR IGNORE INTO website_release_announcements(sha) VALUES(?)',(r['sha'],))
        row=c.execute('SELECT message_id,next_attempt FROM website_release_announcements WHERE sha=?',(r['sha'],)).fetchone()
        if row[0]:return True
        if row[1]>now:return False
        initial=not c.execute('SELECT 1 FROM website_release_announcements WHERE message_id IS NOT NULL LIMIT 1').fetchone()
        if c.execute('UPDATE website_release_announcements SET next_attempt=? WHERE sha=? AND message_id IS NULL AND next_attempt<=?',(now+120,r['sha'],now)).rowcount!=1:return False
    channel=discord_auth.bot('/channels/'+CHANNEL)
    if str(channel.get('guild_id'))!=discord_auth.config()['GUILD_ID'] or channel.get('type') not in (0,5):raise discord_auth.DiscordError('Announcement channel mismatch')
    # Recover from an interrupted send by looking for the exact release footer.
    messages=discord_auth.bot('/channels/'+CHANNEL+'/messages?limit=50')
    footer='Atlantic Coast RP • Office of Command Staff • '+r['sha'][:10]
    bot_id=discord_auth.bot('/users/@me').get('id')
    receipt=next((m for m in messages if m.get('author',{}).get('id')==bot_id and any(e.get('footer',{}).get('text')==footer for e in m.get('embeds',[]))),None)
    if receipt is None:receipt=discord_auth.bot('/channels/'+CHANNEL+'/messages',method='POST',data=payload(r,initial))
    if not discord_auth.snow(receipt.get('id')):return False
    with db() as c:c.execute('UPDATE website_release_announcements SET message_id=? WHERE sha=?',(receipt['id'],r['sha']))
    print('[MDPD] Website announcement delivered: '+r['sha'][:10]+' message '+receipt['id'],flush=True)
    return True
def edit_original(db,r):
    original='1579031785147473932'
    original_sha='fd7b1e45603fa59704232997a983d3a74478741a'
    with db() as c:
        init(c)
        c.execute('CREATE TABLE IF NOT EXISTS website_notice_edits (name TEXT PRIMARY KEY)')
        if c.execute("SELECT 1 FROM website_notice_edits WHERE name='dec6-format'").fetchone():return False
    channel=discord_auth.bot('/channels/'+CHANNEL)
    if str(channel.get('guild_id'))!=discord_auth.config()['GUILD_ID']:raise discord_auth.DiscordError('Announcement channel mismatch')
    path='/channels/'+CHANNEL+'/messages/'+original
    message=discord_auth.bot(path)
    if message.get('author',{}).get('id')!=discord_auth.bot('/users/@me').get('id'):raise discord_auth.DiscordError('Original author mismatch')
    data=payload({'sha':original_sha},True)
    data.pop('nonce',None);data.pop('enforce_nonce',None)
    data['content']='';data['allowed_mentions']={'parse':[]}
    receipt=discord_auth.bot(path,method='PATCH',data=data)
    if receipt.get('id')!=original:raise discord_auth.DiscordError('Edit not confirmed')
    with db() as c:
        c.execute("INSERT OR IGNORE INTO website_notice_edits VALUES('dec6-format')")
        c.execute('INSERT OR REPLACE INTO website_release_announcements(sha,message_id) VALUES(?,?)',(r['sha'],original))
    print('[MDPD] Original announcement edited without ping: '+original,flush=True)
    return True

def worker(db):
    r=release()
    if not r:return
    time.sleep(30)
    while True:
        try:
            if public_live(r):
                if edit_original(db,r):return
                if deliver(db,r,int(time.time())):return
        except Exception as e:print('[MDPD] Website announcement retry: '+type(e).__name__,flush=True)
        time.sleep(30)
