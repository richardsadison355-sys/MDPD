"""Publish public release notes using the existing MDPD Discord bot."""
import os,time,json,hashlib,re
from urllib.request import urlopen,Request
import discord_auth
CHANNEL='1579030847477121064'
PORTAL='https://mdpd-production.up.railway.app'
DPD_BADGE=PORTAL+'/dpd-badge-approved.png?v=dpd-release-20261210'
RELEASE_TITLE='DPD | Website/bot update'
RELEASE_COLOR=0xED4245
RELEASE_FOOTER='Heart of Texas Roleplay • Office of Command Staff • '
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
    intro='**OFFICE OF COMMAND STAFF**\nThe latest Dallas Police Department website/bot update is live. Please review the changes before your next shift.'
    blocks=[]
    for i,(heading,detail) in enumerate(sections,1):
        block=f'**{i:02d} | {heading}**\n{detail}'
        if sum(len(b)+3 for b in blocks)+len(block)>3500:
            blocks.append('*Additional changes are available in the release documentation.*')
            break
        blocks.append(block)
    description=intro+'\n\n━━━━━━━━━━━━━━━━━━\n\n'+'\n\n\u200b\n'.join(blocks)+'\n\n━━━━━━━━━━━━━━━━━━\n\n**PERSONNEL PORTAL**\n[Open the DPD website]('+PORTAL+')'
    return {'content':'','allowed_mentions':{'parse':[]},'nonce':hashlib.sha256(r['sha'].encode()).hexdigest()[:24],'enforce_nonce':True,'embeds':[{'title':RELEASE_TITLE,'description':description,'color':RELEASE_COLOR,'thumbnail':{'url':DPD_BADGE},'footer':{'text':RELEASE_FOOTER+r['sha'][:10]}}],'components':[{'type':1,'components':[{'type':2,'style':5,'label':'Open DPD Portal','url':PORTAL}]}]}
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
    footers={RELEASE_FOOTER+r['sha'][:10],'Atlantic Coast RP • Office of Command Staff • '+r['sha'][:10]}
    bot_id=discord_auth.bot('/users/@me').get('id')
    receipt=next((m for m in messages if m.get('author',{}).get('id')==bot_id and any(e.get('footer',{}).get('text') in footers for e in m.get('embeds',[]))),None)
    if receipt is None:receipt=discord_auth.bot('/channels/'+CHANNEL+'/messages',method='POST',data=payload(r,initial))
    if not discord_auth.snow(receipt.get('id')):return False
    with db() as c:c.execute('UPDATE website_release_announcements SET message_id=? WHERE sha=?',(receipt['id'],r['sha']))
    print('[MDPD] Website announcement delivered: '+r['sha'][:10]+' message '+receipt['id'],flush=True)
    return True
def consolidate(db,r):
    with db() as c:
        init(c)
        c.execute('CREATE TABLE IF NOT EXISTS website_notice_edits (name TEXT PRIMARY KEY)')
        if c.execute("SELECT 1 FROM website_notice_edits WHERE name='dec4-6-consolidated'").fetchone():return False
    channel=discord_auth.bot('/channels/'+CHANNEL)
    if str(channel.get('guild_id'))!=discord_auth.config()['GUILD_ID']:raise discord_auth.DiscordError('Announcement channel mismatch')
    bot_id=discord_auth.bot('/users/@me').get('id')
    for mid in ('1579031785147473932','1579032375835500626'):
        path='/channels/'+CHANNEL+'/messages/'+mid
        old=discord_auth.bot(path,missing=True)
        if old is None:continue
        if old.get('author',{}).get('id')!=bot_id:raise discord_auth.DiscordError('Original author mismatch')
        discord_auth.bot(path,method='DELETE',missing=True)
    notes=[["December 4 • Portal experience","Navigation was reorganized into clearer text-based groups, with search and sidebar scroll retained. Profile and personal files moved to header controls. Discord avatars, custom profile pictures and profile banners were improved; animated banners remain restricted to authorized accounts. Rank labels were updated without changing permissions."],["December 5 • Reliability and access","Fixed the logged-out blank screen and rebuilt the division document center. Captain+ command has full divisional document clearance. Officer+ can browse recruitment for all five divisions; approval is required to unlock protected resources."],["December 5 • Police reports","CAD-style report entry and protected PDF export are available. Supervisory reports are restricted to LT+. LT+ review ordinary reports; Captain+ may amend submitted reports and new Captain+ reports are automatically approved with audit history."],["December 5 • Division recruitment","K9, SWAT, Air/Marine, Traffic and FTO applications are available inside the division directory. Written applications use two steps, study materials, answer elimination and a 20-question forward-only quiz. Progress is saved and Captain+ reviews applications. Approved membership unlocks resources."],["December 5 • Divisional documents","All five divisional SOPs were expanded to four pages. Rank structure documents and private online divisional forms are available to authorized users. Command has separate application and form review queues. Newly issued divisional strikes can trigger private Discord warnings."],["December 5–6 • Personnel records","Quick Links was replaced by personnel tools. Authorized FTOs submit ride-alongs through an Add Ride Along dialog. Recipients can review and sign their own evaluation; linked recipients receive a Discord review link. Activity logs are private and routed to command for approval."],["December 6 • Leave of absence","LOA Personnel allows members to submit leave dates and reasons and track decisions. Captain+ can approve or deny requests in LOA Management with a recorded review note."],["December 6 • Policy library","Captain+ can replace the operational SOP PDF. The signed V2.01 handbook dated 12/5/2026 is prepared for publication by command; uploading it is still required. Separate radio, training and divisional documents remain available."],["December 5 • Removed features","Legacy Microsoft Forms navigation, departmental assignments and Google Drive integration have been removed. Historical assignment records are preserved; the temporary coursework features are no longer available."],["December 6 • Discord updates","Successful website releases now generate automatic Discord announcements with numbered headings, improved spacing, a portal button and duplicate protection. This consolidated notice replaces the two earlier announcements."]]
    footer='Atlantic Coast RP • Office of Command Staff • December 4–6 consolidated'
    blocks=[f'**{i:02d} | {a}**\n{b}' for i,(a,b) in enumerate(notes,1)]
    embeds=[{'title':'MDPD | December 4–6, 2026 • Website Update','description':'**OFFICE OF COMMAND STAFF**\n\nWe apologize for the earlier ghost ping and duplicate announcements. Both previous notices have been removed. This is the consolidated update for December 4–6, with no additional server-wide ping.\n\n━━━━━━━━━━━━━━━━━━\n\n'+'\n\n\u200b\n'.join(blocks[:5]),'color':0x174A35},{'title':'Personnel, policy & system updates','description':'\n\n\u200b\n'.join(blocks[5:])+'\n\n━━━━━━━━━━━━━━━━━━\n\n**PERSONNEL PORTAL**\n[Open the MDPD website]('+PORTAL+')','color':0x174A35,'footer':{'text':footer}}]
    data={'content':'','allowed_mentions':{'parse':[]},'nonce':'mdpd-dec4-6-consolidated','enforce_nonce':True,'embeds':embeds,'components':[{'type':1,'components':[{'type':2,'style':5,'label':'Open MDPD Portal','url':PORTAL}]}]}
    assert all(len(e['description'])<=4096 for e in embeds)
    messages=discord_auth.bot('/channels/'+CHANNEL+'/messages?limit=50')
    receipt=next((m for m in messages if m.get('author',{}).get('id')==bot_id and any(e.get('footer',{}).get('text')==footer for e in m.get('embeds',[]))),None)
    if receipt is None:receipt=discord_auth.bot('/channels/'+CHANNEL+'/messages',method='POST',data=data)
    if not discord_auth.snow(receipt.get('id')):raise discord_auth.DiscordError('Consolidated message not confirmed')
    with db() as c:
        c.execute("INSERT OR IGNORE INTO website_notice_edits VALUES('dec4-6-consolidated')")
        c.execute('INSERT OR REPLACE INTO website_release_announcements(sha,message_id) VALUES(?,?)',(r['sha'],receipt['id']))
    print('[MDPD] Both old announcements removed; consolidated notice sent without ping: '+receipt['id'],flush=True)
    return True

def silent_release():
    return '[skip-discord]' in os.environ.get('RAILWAY_GIT_COMMIT_MESSAGE','').casefold()

def worker(db):
    r=release()
    if not r:return
    time.sleep(30)
    while True:
        try:
            if public_live(r):
                if silent_release():
                    with db() as c:
                        init(c)
                        c.execute('INSERT OR REPLACE INTO website_release_announcements(sha,message_id) VALUES(?,?)',(r['sha'],'suppressed'))
                    print('[MDPD] Discord announcement intentionally suppressed for '+r['sha'][:10],flush=True)
                    return
                if consolidate(db,r):return
                if deliver(db,r,int(time.time())):return
        except Exception as e:print('[MDPD] Website announcement retry: '+type(e).__name__,flush=True)
        time.sleep(30)
