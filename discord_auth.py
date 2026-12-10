"""Discord OAuth2 integration. No Discord credentials or OAuth tokens are persisted."""
import os,json,secrets,time,hashlib,hmac,re,base64,io
from PIL import Image,ImageOps
from urllib.parse import urlencode,parse_qs,urlparse
from urllib.request import Request,urlopen
from urllib.error import HTTPError,URLError
from http.cookies import SimpleCookie
from threading import Lock
API='https://discord.com/api/v10'
INVITE='https://discord.gg/Qcabk5txbw'
REDIRECT='https://mdpd-production.up.railway.app/api/discord/callback'
CACHE={}; ROLE_CACHE={}; CACHE_LOCK=Lock()
STANDARD_SESSION_SECONDS=12*60*60
REMEMBER_SESSION_SECONDS=30*24*60*60
class DiscordError(Exception):pass
def digest(s):return hashlib.sha256(s.encode()).hexdigest()
def snow(v):return isinstance(v,str) and bool(re.fullmatch(r'[0-9]{15,22}',v))
def config():
    return {k:os.environ.get('DISCORD_'+k,'').strip() for k in ('CLIENT_ID','CLIENT_SECRET','BOT_TOKEN','GUILD_ID','ROLE_MAP')}
def manual_mapping(levels):
    try:
        m=json.loads(config()['ROLE_MAP'] or '{}')
        if not isinstance(m,dict) or any(not snow(k) or not isinstance(v,str) or v not in levels for k,v in m.items()):raise ValueError()
        return m
    except (ValueError,TypeError):raise DiscordError('Role mapping is invalid.')
def ready():
    c=config();return snow(c['CLIENT_ID']) and snow(c['GUILD_ID']) and bool(c['CLIENT_SECRET'] and c['BOT_TOKEN'])
def request(path,method='GET',data=None,auth=None,form=False,missing=False):
    headers={'Accept':'application/json','User-Agent':'MDPD-ACRP-Portal/1.0'}
    if auth:headers['Authorization']=auth
    body=None
    if data is not None:
        headers['Content-Type']='application/x-www-form-urlencoded' if form else 'application/json'
        body=(urlencode(data) if form else json.dumps(data)).encode()
    try:
        with urlopen(Request(API+path,data=body,headers=headers,method=method),timeout=8) as r:
            raw=r.read(2000000);return json.loads(raw) if raw else {}
    except HTTPError as e:
        if missing and e.code==404:return None
        raise DiscordError('Discord rejected the request. Check bot configuration and permissions.') from None
    except (URLError,TimeoutError,ValueError,OSError):raise DiscordError('Discord is temporarily unavailable.') from None
def bot(path,**kw):
    token=config()['BOT_TOKEN']
    if not token:raise DiscordError('Discord bot is not configured.')
    return request(path,auth='Bot '+token,**kw)
def guild_path():
    g=config()['GUILD_ID']
    if not snow(g):raise DiscordError('Discord server ID is not configured.')
    return '/guilds/'+g
def verify_guild():
    invite=request('/invites/Qcabk5txbw')
    if str(invite.get('guild',{}).get('id',''))!=config()['GUILD_ID']:raise DiscordError('Invite and configured server do not match.')
def role_catalog(fresh=False):
    g=config()['GUILD_ID']
    if not fresh:
        with CACHE_LOCK:
            cached=ROLE_CACHE.get(g)
            if cached and cached[0]>time.monotonic():return cached[1]
    verify_guild()
    rs=bot(guild_path()+'/roles')
    if not isinstance(rs,list) or any(not isinstance(r,dict) or not snow(r.get('id')) or not isinstance(r.get('name'),str) for r in rs):raise DiscordError('Discord role list unavailable.')
    with CACHE_LOCK:
        ROLE_CACHE.clear();ROLE_CACHE[g]=(time.monotonic()+30,rs)
    return rs
def role_name(name):
    value=' '.join(name.casefold().split())
    if value.startswith('★》') and value.endswith('《★'):
        value=value[2:-2].strip()
        if value.startswith('mdpd '):value=value[5:].strip()
        elif value.startswith('dpd '):value=value[4:].strip()
    return value[7:].strip() if value.startswith('mdpd | ') else value[6:].strip() if value.startswith('dpd | ') else value
def generated_rank_role(r,levels):
    return r.get('name','') in {prefix+rank for rank in levels for prefix in ('MDPD | ','DPD | ')}
def discover_mapping(rs,levels,explicit,guild_id):
    # Exact department rank names and a small set of known aliases only.
    # Duplicate or ambiguous names cannot auto-map; managed roles never map.
    aliases={role_name(r):r for r in levels}
    for alias,rank in {'police officer':'Officer','lieutenant':'LT','police lieutenant':'LT','police sergeant':'Sergeant','police captain':'Captain','commander':'Police Commander','assistant chief':'Assistant Chief of Police','chief of police':'Chief','corporal':'Police Corporal','senior officer':'Senior Police Officer','probationary officer':'Probie','police cadet':'Cadet','police corporal':'Police Corporal','police commander':'Police Commander','deputy chief of police':'Deputy Chief'}.items():
        if rank in levels:aliases[alias]=rank
    candidates={}
    eligible={}
    for r in rs:
        rid=r['id']
        if rid==guild_id or r.get('managed') or role_name(r['name'])=='@everyone' or generated_rank_role(r,levels):continue
        eligible[rid]=r
        rank=aliases.get(role_name(r['name']))
        if rank:candidates.setdefault(rank,[]).append(rid)
    result={ids[0]:rank for rank,ids in candidates.items() if len(ids)==1}
    # Explicit ID mappings take precedence over discovery for that role.
    result.update({rid:rank for rid,rank in explicit.items() if rid in eligible})
    return result
def bindings(c):
    if c is None:return {}
    return {rank:role_id for rank,role_id in c.execute('SELECT rank,role_id FROM discord_rank_bindings WHERE guild_id=?',(config()['GUILD_ID'],))}
def mapping(levels,rs=None,c=None):
    rs=role_catalog() if rs is None else rs
    bound=bindings(c)
    result=discover_mapping(rs,levels,manual_mapping(levels),config()['GUILD_ID'])
    # A saved binding replaces automatic and environment mappings for that rank.
    eligible={r['id'] for r in rs if not r.get('managed') and r['id']!=config()['GUILD_ID'] and r['name']!='@everyone' and not generated_rank_role(r,levels)}
    bound={rank:rid for rank,rid in bound.items() if rid in eligible}
    result={rid:rank for rid,rank in result.items() if rank not in bound and rid not in bound.values()}
    result.update({rid:rank for rank,rid in bound.items() if rid in eligible and rank in levels})
    return result
def save_binding(c,rank,rid,levels,actor):
    if rank not in levels:raise DiscordError('Invalid website rank.')
    guild=config()['GUILD_ID']
    if not snow(guild):raise DiscordError('Server ID missing.')
    if rid:
        if not snow(rid):raise DiscordError('Invalid Discord role ID.')
        rs=role_catalog(fresh=True)
        if not any(r['id']==rid and rid!=guild and not r.get('managed') and r['name']!='@everyone' and not generated_rank_role(r,levels) for r in rs):raise DiscordError('Select an existing server role, not a generated MDPD rank role.')
        if c.execute('SELECT 1 FROM discord_rank_bindings WHERE guild_id=? AND role_id=? AND rank<>?',(guild,rid,rank)).fetchone():raise DiscordError('Role is already bound to another rank.')
        c.execute('INSERT INTO discord_rank_bindings(guild_id,rank,role_id,updated_by) VALUES(?,?,?,?) ON CONFLICT(guild_id,rank) DO UPDATE SET role_id=excluded.role_id,updated_by=excluded.updated_by',(guild,rank,rid,actor))
    else:c.execute('DELETE FROM discord_rank_bindings WHERE guild_id=? AND rank=?',(guild,rank))

def member(uid,access=None,fresh=False):
    if not snow(uid):raise DiscordError('Invalid Discord user ID.')
    key=(config()['GUILD_ID'],uid)
    if not fresh and not access:
        with CACHE_LOCK:
            cached=CACHE.get(key)
            if cached and cached[0]>time.monotonic():return cached[1]
    path=guild_path()+'/members/'+uid
    m=bot(path,missing=True)
    if m is None and access:
        bot(path,method='PUT',data={'access_token':access})
        m=bot(path,missing=True)
    if not isinstance(m,dict) or m.get('pending') or not isinstance(m.get('roles'),list):raise DiscordError('Server membership or membership screening is incomplete.')
    if str(m.get('user',{}).get('id',''))!=uid:raise DiscordError('Discord member identity could not be verified.')
    with CACHE_LOCK:
        if len(CACHE)>5000:CACHE.clear()
        CACHE[key]=(time.monotonic()+20,m)
    return m
def rank_for(m,levels,c=None):
    roles=mapping(levels,c=c)
    ranks=[roles[r] for r in m.get('roles',[]) if r in roles]
    order=list(levels)
    if not ranks:
        if 'Cadet' not in levels:raise DiscordError('Minimum Cadet rank unavailable.')
        return 'Cadet'
    return max(ranks,key=lambda r:(levels[r],order.index(r)))
def cap_user(u,rank,levels):
    if rank not in levels or u['rank'] not in levels:raise DiscordError('Invalid rank.')
    v=dict(u);order=list(levels)
    v['rank']=min((u['rank'],rank),key=lambda r:(levels[r],order.index(r)))
    v['level']=min(u['level'],levels[v['rank']],levels[rank])
    return v
def migrate(c):
    c.execute('CREATE TABLE IF NOT EXISTS discord_profile_meta(discord_id TEXT PRIMARY KEY,banner TEXT NOT NULL,premium_type INTEGER NOT NULL,verified_at INTEGER NOT NULL)')
    c.execute('CREATE TABLE IF NOT EXISTS profile_avatars(user_id INTEGER PRIMARY KEY REFERENCES users(id),image BLOB NOT NULL,version TEXT NOT NULL)')
    c.execute('CREATE TABLE IF NOT EXISTS discord_links(user_id INTEGER PRIMARY KEY REFERENCES users(id),discord_id TEXT NOT NULL UNIQUE,linked_at TEXT NOT NULL)')
    c.execute('CREATE TABLE IF NOT EXISTS discord_oauth_states(state TEXT PRIMARY KEY,expires INTEGER NOT NULL,local_user INTEGER,local_session TEXT,remember INTEGER NOT NULL DEFAULT 0,silent INTEGER NOT NULL DEFAULT 0)')
    columns={r[1] for r in c.execute('PRAGMA table_info(discord_oauth_states)')}
    for name in ('remember','silent'):
        if name not in columns:c.execute('ALTER TABLE discord_oauth_states ADD COLUMN '+name+' INTEGER NOT NULL DEFAULT 0')
    c.execute('CREATE TABLE IF NOT EXISTS discord_sessions(token TEXT PRIMARY KEY,discord_id TEXT NOT NULL)')
    c.execute('CREATE TABLE IF NOT EXISTS discord_rank_bindings(guild_id TEXT NOT NULL,rank TEXT NOT NULL,role_id TEXT NOT NULL,updated_by TEXT NOT NULL,PRIMARY KEY(guild_id,rank),UNIQUE(guild_id,role_id))')
def flow_name(state):
    return '__Host-mdpd_oauth_'+digest(state)[:24]
def cookie(h,v,maxage,state=None):
    name=flow_name(state or v) if (state or v) else 'mdpd_discord_state'
    return name+'='+v+'; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age='+str(maxage)
def flow_matches(headers,state):
    if not isinstance(state,str) or not re.fullmatch(r'[A-Za-z0-9_-]{43}',state):return False
    cookies=SimpleCookie()
    try:cookies.load(headers.get('Cookie',''))
    except Exception:return False
    saved=cookies.get(flow_name(state))
    return bool(saved and hmac.compare_digest(saved.value,state))

def redirect(h,url,cookies=()):
    h.send_response(303);h.send_header('Location',url);h.send_header('Cache-Control','no-store');h.send_header('Referrer-Policy','no-referrer')
    for value in cookies:h.send_header('Set-Cookie',value)
    h.send_header('Content-Length','0');h.end_headers()
def error(h,code,state=None):
    print('[MDPD] Discord sign-in result: '+code,flush=True)
    redirect(h,'/?discord_status='+code,[cookie(h,'',0,state)] if state else [])
def session_cookie(h,token,remember=False):
    # Preserve the existing portal cookie name and ordinary login behavior.
    original=h.cookie(token)
    if not remember:return original
    jar=SimpleCookie();jar.load(original)
    if len(jar)!=1:raise DiscordError('Invalid portal session cookie.')
    morsel=next(iter(jar.values()))
    if morsel.value!=token:raise DiscordError('Invalid portal session cookie.')
    morsel['max-age']=str(REMEMBER_SESSION_SECONDS)
    morsel['expires']=''
    morsel['path']='/'
    morsel['domain']=''
    morsel['secure']=True
    morsel['httponly']=True
    morsel['samesite']='Lax'
    return morsel.OutputString()
def begin_flow(h,c,u=None,s=None,link=False,remember=False,silent=False,previous=None):
    state=secrets.token_urlsafe(32);t=int(time.time())
    remember=bool(remember and not link);silent=bool(silent and remember)
    c.execute('DELETE FROM discord_oauth_states WHERE expires<?',(t,))
    c.execute('INSERT INTO discord_oauth_states(state,expires,local_user,local_session,remember,silent) VALUES(?,?,?,?,?,?)',(digest(state),t+600,u['id'] if link else None,s['token'] if link else None,int(remember),int(silent)));c.commit()
    q=urlencode({'client_id':config()['CLIENT_ID'],'response_type':'code','redirect_uri':REDIRECT,'scope':'identify guilds.join','state':state,'prompt':'none' if silent else 'consent'})
    cookies=[cookie(h,state,600)]
    if previous:cookies.append(cookie(h,'',0,previous))
    redirect(h,'https://discord.com/oauth2/authorize?'+q,cookies)
def start(h,c,u,s,link,levels):
    if not ready():return error(h,'setup')
    if link and (not u or u['must_change'] or u.get('must_complete_profile') or not s):return error(h,'local')
    remember=not link and parse_qs(urlparse(h.path).query).get('remember')==['1']
    return begin_flow(h,c,u,s,link,remember,silent=remember)
def callback(h,c,levels,one,audit,now,hashpw):
    q=parse_qs(urlparse(h.path).query);state=q.get('state',[''])[0];code=q.get('code',[''])[0]
    if not flow_matches(h.headers,state):return error(h,'browser')
    c.execute('BEGIN IMMEDIATE')
    row=one(c,'SELECT * FROM discord_oauth_states WHERE state=? AND expires>?',(digest(state),int(time.time())))
    c.execute('DELETE FROM discord_oauth_states WHERE state=?',(digest(state),));c.commit()
    if not row:return error(h,'expired',state)
    remember=bool(row.get('remember') and row['local_user'] is None)
    # Discord may require initial consent or a fresh Discord login. Retry once with
    # interactive consent, a new state, and the same remembered-device preference.
    if row.get('silent') and remember and q.get('error',[''])[0] in ('consent_required','interaction_required','login_required') and ready():
        return begin_flow(h,c,remember=True,silent=False,previous=state)
    if q.get('error') or not code:return error(h,'cancelled',state)
    if len(code)>1024 or not ready():return error(h,'setup',state)
    stage='token'
    try:
        cfg=config()
        tok=request('/oauth2/token',method='POST',form=True,data={'client_id':cfg['CLIENT_ID'],'client_secret':cfg['CLIENT_SECRET'],'grant_type':'authorization_code','code':code,'redirect_uri':REDIRECT})
        access=tok.get('access_token')
        if not isinstance(access,str) or not access:raise DiscordError('OAuth token missing.')
        stage='identity'
        me=request('/users/@me',auth='Bearer '+access);uid=me.get('id')
        if not snow(uid):raise DiscordError('Invalid Discord identity.')
        if row['local_user'] is not None:
            local=one(c,'SELECT u.* FROM users u JOIN sessions s ON s.user_id=u.id WHERE u.id=? AND s.token=? AND s.expires>? AND u.active=1 AND u.deleted=0',(row['local_user'],row['local_session'],int(time.time())))
            if not local or local['must_change'] or local.get('must_complete_profile'):return error(h,'local',state)
        else:
            local=one(c,'SELECT u.* FROM users u JOIN discord_links l ON l.user_id=u.id WHERE l.discord_id=? AND u.active=1 AND u.deleted=0',(uid,))

        # Verify configured server and invite refer to the same guild before joining.
        stage='guild'
        verify_guild()
        stage='membership'
        m=member(uid,access=access,fresh=True)
        stage='rank'
        if m.get('user',{}).get('bot') or m.get('user',{}).get('system'):raise DiscordError('Human server member required.')
        rank=rank_for(m,levels,c)
        stage='account'
        c.execute('BEGIN IMMEDIATE')
        if row['local_user'] is None:
            local=one(c,'SELECT u.* FROM users u JOIN discord_links l ON l.user_id=u.id WHERE l.discord_id=? AND u.active=1 AND u.deleted=0',(uid,))
            if local is None and one(c,'SELECT user_id FROM discord_links WHERE discord_id=?',(uid,)):raise DiscordError('Linked account inactive.')
        if local is None:
            name=str(me.get('username') or uid)[:100]
            display=str(me.get('global_name') or name)[:100]
            if one(c,'SELECT id FROM users WHERE username=? OR discord=? COLLATE NOCASE OR discord=? COLLATE NOCASE',('discord-'+uid,name,uid)):
                c.rollback();return error(h,'unlinked',state)
            i=c.execute('INSERT INTO users(username,password,discord,fivem,rank,callsign,level,must_change,created,display_name,must_complete_profile) VALUES(?,?,?,?,?,?,?,?,?,?,?)',('discord-'+uid,hashpw(secrets.token_urlsafe(48)),name,display,rank,'D-'+uid,levels[rank],0,now(),display,1)).lastrowid
            c.execute('INSERT INTO discord_links VALUES(?,?,?)',(i,uid,now()))
            local=one(c,'SELECT * FROM users WHERE id=?',(i,))
            audit(c,local,'Discord account created','Verified Discord rank '+rank)
        current=one(c,'SELECT * FROM users WHERE id=? AND active=1 AND deleted=0',(local['id'],))
        if not current:raise DiscordError('Account inactive.')
        existing=one(c,'SELECT * FROM discord_links WHERE user_id=? OR discord_id=?',(local['id'],uid))
        if existing and (existing['user_id']!=local['id'] or existing['discord_id']!=uid):raise DiscordError('Account already linked.')
        if row['local_user'] is not None:
            if not one(c,'SELECT token FROM sessions WHERE token=? AND user_id=? AND expires>?',(row['local_session'],local['id'],int(time.time()))):raise DiscordError('Local session expired.')
            c.execute('INSERT OR IGNORE INTO discord_links VALUES(?,?,?)',(local['id'],uid,now()));audit(c,current,'Discord account linked','Verified Discord ID '+uid)
        elif not existing:raise DiscordError('Account link removed.')
        record_profile_meta(c,uid,me)
        token=secrets.token_urlsafe(32);csrf=secrets.token_urlsafe(24);t=int(time.time())
        c.execute('DELETE FROM sessions WHERE expires<?',(t,));c.execute('DELETE FROM discord_sessions WHERE token NOT IN (SELECT token FROM sessions)')
        lifetime=REMEMBER_SESSION_SECONDS if remember else STANDARD_SESSION_SECONDS
        browser_cookie=session_cookie(h,token,remember)
        c.execute('INSERT INTO sessions VALUES(?,?,?,?)',(digest(token),local['id'],csrf,t+lifetime))
        c.execute('INSERT INTO discord_sessions VALUES(?,?)',(digest(token),uid))
        c.execute('UPDATE users SET onboarding_download=0 WHERE id=?',(local['id'],));audit(c,current,'Discord login','Verified guild membership and mapped role');c.commit()
        print('[MDPD] Discord sign-in result: success',flush=True)
        redirect(h,'/',[browser_cookie,cookie(h,'',0,state)])
    except (DiscordError,KeyError,TypeError,ValueError):
        c.rollback();return error(h,stage,state)
    except Exception:
        c.rollback();return error(h,'account',state)
def provision_member(c,m,role_map,levels,one,audit,now,hashpw):
    user=m.get('user',{});uid=user.get('id')
    if not snow(uid) or user.get('bot') or user.get('system') or m.get('pending'):return 'skipped'
    if not isinstance(m.get('roles'),list):raise DiscordError('Invalid membership data.')
    order=list(levels)
    ranks=[role_map[r] for r in m['roles'] if r in role_map]
    # Unranked members can create minimum-access accounts on their own OAuth login.
    # Do not mass-provision unranked community members; downgrade existing links.
    rank=max(ranks,key=lambda r:(levels[r],order.index(r))) if ranks else 'Cadet'
    name=str(user.get('username') or uid)[:100]
    display=str(m.get('nick') or user.get('global_name') or name)[:100]
    local=one(c,'SELECT u.* FROM users u JOIN discord_links l ON l.user_id=u.id WHERE l.discord_id=?',(uid,))
    if local:
        if not local['active'] or local['deleted']:return 'inactive'
        if local['rank'] not in levels:return 'conflict'
        if not ranks and not local['username'].startswith('discord-'):return 'unchanged'
        if local['rank']==rank and local['level']==levels[rank]:return 'unchanged'
        promotion=order.index(rank)>order.index(local['rank']) or levels[rank]>local['level']
        if promotion and one(c,"SELECT id FROM discipline WHERE user_id=? AND kind='Strike' AND expires>? LIMIT 1",(local['id'],int(time.time()))):return 'strike_blocked'
        c.execute('UPDATE users SET rank=?,level=? WHERE id=?',(rank,levels[rank],local['id']))
        audit(c,local,'Discord rank synchronized',local['rank']+' → '+rank)
        return 'updated'
    if not ranks:return 'unranked'
    # Names are not verified identity claims; do not attach an existing account by name.
    if one(c,'SELECT id FROM users WHERE username=? COLLATE NOCASE OR username=? COLLATE NOCASE OR discord=? COLLATE NOCASE OR discord=? COLLATE NOCASE OR callsign=?',('discord-'+uid,name,name,uid,'D-'+uid)):return 'conflict'
    i=c.execute('INSERT INTO users(username,password,discord,fivem,rank,callsign,level,must_change,created,display_name,must_complete_profile) VALUES(?,?,?,?,?,?,?,?,?,?,?)',('discord-'+uid,hashpw(secrets.token_urlsafe(48)),name,display,rank,'D-'+uid,levels[rank],0,now(),display,1)).lastrowid
    c.execute('INSERT INTO discord_links VALUES(?,?,?)',(i,uid,now()))
    audit(c,one(c,'SELECT * FROM users WHERE id=?',(i,)),'Discord account auto-provisioned','Verified Discord ID '+uid+' / '+rank)
    return 'created'
SYNC_STATUS={'status':'Waiting for first sync'}
def provision_sweep(db,levels,one,audit,now,hashpw):
    if not ready():raise DiscordError('Discord configuration incomplete.')
    catalog=role_catalog(fresh=True)
    with db() as c:mp=mapping(levels,catalog,c)
    # Read the actual server membership from Discord; never accept user-submitted roles.
    counts={k:0 for k in ('created','updated','unchanged','inactive','conflict','strike_blocked','unranked','skipped')}
    after='0'
    for _ in range(100):
        members=bot(guild_path()+'/members?'+urlencode({'limit':1000,'after':after}))
        if not isinstance(members,list) or len(members)>1000:raise DiscordError('Invalid server member list.')
        for m in members:
            if not isinstance(m,dict) or not snow(m.get('user',{}).get('id')):raise DiscordError('Invalid server member record.')
        with db() as c:
            c.execute('BEGIN IMMEDIATE')
            # Re-read role bindings under the transaction in case command changed them.
            mp=mapping(levels,catalog,c)
            for m in members:
                result=provision_member(c,m,mp,levels,one,audit,now,hashpw);counts[result]+=1
            c.commit()
        if len(members)<1000:break
        last=str(max(int(m['user']['id']) for m in members))
        if int(last)<=int(after):raise DiscordError('Member pagination failed.')
        after=last
    else:raise DiscordError('Member scan limit reached.')
    return counts
def provision_worker(db,levels,one,audit,now,hashpw):
    global SYNC_STATUS
    try: dpd_role_rebrand()
    except Exception as exc: print('[DPD] Role rebrand unavailable: '+type(exc).__name__,flush=True)
    while True:
        try:
            counts=provision_sweep(db,levels,one,audit,now,hashpw)
            SYNC_STATUS={'status':'Completed','checked_at':now(),**counts}
            print('[MDPD] Discord provisioning: '+json.dumps(counts),flush=True)
        except Exception as exc:
            SYNC_STATUS={'status':'Unavailable; will retry','checked_at':now()}
            print('[MDPD] Discord provisioning unavailable: '+(str(exc) if isinstance(exc,DiscordError) else type(exc).__name__),flush=True)
        time.sleep(120)
def verify_session(c,u,s,levels,one):
    if not u or not s:return u,s
    if not u.get('active',1) or u.get('deleted',0):return None,None
    d=one(c,'SELECT discord_id FROM discord_sessions WHERE token=?',(s['token'],))
    link=one(c,'SELECT discord_id FROM discord_links WHERE user_id=?',(u['id'],))
    if not link:return (None,None) if d or u['username'].startswith('discord-') else (u,s)
    if d and link['discord_id']!=d['discord_id']:return None,None
    try:
        m=member(link['discord_id'])
        if m.get('user',{}).get('bot') or m.get('user',{}).get('system'):return None,None
        rank=rank_for(m,levels,c)
        s['discord_rank']=rank;s['discord_role_ids']=m['roles']
        return cap_user(u,rank,levels),s
    except DiscordError:return None,None
def avatar_url(m):
    user=m.get('user',{})
    uid=user.get('id')
    if not snow(uid):return ''
    guild=config()['GUILD_ID']
    guild_avatar=m.get('avatar')
    valid=lambda v:isinstance(v,str) and bool(re.fullmatch(r'(?:a_)?[0-9a-fA-F]{32}',v))
    if valid(user.get('avatar')):
        return 'https://cdn.discordapp.com/avatars/'+uid+'/'+user['avatar']+'.png?size=128'
    if snow(guild) and valid(guild_avatar):
        return 'https://cdn.discordapp.com/guilds/'+guild+'/users/'+uid+'/avatars/'+guild_avatar+'.png?size=128'
    discriminator=user.get('discriminator','0')
    index=int(discriminator)%5 if isinstance(discriminator,str) and discriminator.isdigit() and discriminator!='0' else (int(uid)>>22)%6
    return 'https://cdn.discordapp.com/embed/avatars/'+str(index)+'.png'
def clean_avatar(encoded):
    if not isinstance(encoded,str) or len(encoded)>1400000:raise ValueError('Choose an image under 1 MB after resizing.')
    raw=base64.b64decode(encoded,validate=True)
    if not raw or len(raw)>1000000:raise ValueError('Invalid image size.')
    return normalize_avatar(raw)
def normalize_avatar(raw):
    with Image.open(io.BytesIO(raw)) as im:
        if im.format not in ('JPEG','PNG','WEBP','GIF') or im.width*im.height>16000000:raise ValueError('Unsupported image or dimensions.')
        im=ImageOps.fit(ImageOps.exif_transpose(im).convert('RGB'),(256,256))
        out=io.BytesIO();im.save(out,format='JPEG',quality=88,optimize=True)
        return out.getvalue()
def avatar_image(c,u,one):
    custom=one(c,'SELECT image FROM profile_avatars WHERE user_id=?',(u['id'],))
    if custom:return bytes(custom['image'])
    link=one(c,'SELECT discord_id FROM discord_links WHERE user_id=?',(u['id'],))
    if not link:return None
    try:
        url=avatar_url(member(link['discord_id']))
        if not url:return None
        with urlopen(Request(url,headers={'User-Agent':'MDPD-ACRP-Portal/1.0'}),timeout=5) as r:
            if urlparse(r.geturl()).hostname!='cdn.discordapp.com':return None
            raw=r.read(1000001)
        if len(raw)>1000000:return None
        return normalize_avatar(raw)
    except (DiscordError,OSError,ValueError,Image.DecompressionBombError):return None
def serve_avatar(h,c,u,one):
    raw=avatar_image(c,u,one)
    if not raw:
        h.send_response(404);h.send_header('Content-Length','0');h.end_headers();return
    h.send_response(200);h.send_header('Content-Type','image/jpeg');h.send_header('Content-Length',str(len(raw)));h.send_header('Cache-Control','private, max-age=60');h.send_header('X-Content-Type-Options','nosniff');h.end_headers();h.wfile.write(raw)
def update_avatar(c,u,d,require,audit):
    mode=d.get('mode')
    require(mode in ('upload','discord'),'Invalid profile picture action.',400)
    if mode=='discord':
        c.execute('DELETE FROM profile_avatars WHERE user_id=?',(u['id'],))
    else:
        try:raw=clean_avatar(d.get('picture'))
        except (ValueError,OSError,Image.DecompressionBombError):require(False,'Select a valid PNG, JPEG, WebP or GIF image.',400);return
        version=hashlib.sha256(raw).hexdigest()[:20]
        c.execute('INSERT INTO profile_avatars VALUES(?,?,?) ON CONFLICT(user_id) DO UPDATE SET image=excluded.image,version=excluded.version',(u['id'],raw,version))
    audit(c,u,'Profile picture updated','Custom picture' if mode=='upload' else 'Discord/default picture')
    return {'ok':True}
PROFILE_VERIFY_TTL=43200
BANNER_ANIMATION_EXCEPTIONS=frozenset({'739984191122440334'})
BANNER_CACHE={}
def safe_banner(value):
    return value if isinstance(value,str) and re.fullmatch(r'(?:a_)?[0-9a-fA-F]{32}',value) else ''
def record_profile_meta(c,uid,me):
    if not snow(uid) or me.get('id')!=uid:raise DiscordError('Profile identity mismatch.')
    premium=me.get('premium_type')
    if type(premium) is not int or premium not in (0,1,2,3):premium=-1
    c.execute('INSERT INTO discord_profile_meta VALUES(?,?,?,?) ON CONFLICT(discord_id) DO UPDATE SET banner=excluded.banner,premium_type=excluded.premium_type,verified_at=excluded.verified_at',(uid,safe_banner(me.get('banner')),premium,int(time.time())))
def banner_details(c,uid,one):
    if not snow(uid):return {'banner_url':'','banner_animated':False,'nitro_status':'unverified'}
    meta=one(c,'SELECT * FROM discord_profile_meta WHERE discord_id=?',(uid,))
    recent=bool(meta and 0<=int(time.time())-meta['verified_at']<PROFILE_VERIFY_TTL)
    premium=meta['premium_type'] if recent else -1
    # Only full Nitro (type 2) qualifies. Do not infer paid status from boosting, badges, or a GIF hash.
    status='verified' if premium==2 else 'not_eligible' if premium in (0,1,3) else 'unverified'
    exception=uid in BANNER_ANIMATION_EXCEPTIONS
    banner=safe_banner(meta['banner']) if recent or (exception and meta) else ''
    try:
        with CACHE_LOCK:cached=BANNER_CACHE.get(uid)
        if cached and cached[0]>time.monotonic():user=cached[1]
        else:
            user=bot('/users/'+uid)
            if not isinstance(user,dict) or user.get('id')!=uid:raise DiscordError('Profile identity mismatch.')
            with CACHE_LOCK:
                if len(BANNER_CACHE)>5000:BANNER_CACHE.clear()
                BANNER_CACHE[uid]=(time.monotonic()+60,user)
        if 'banner' in user:banner=safe_banner(user['banner'])
    except DiscordError:pass
    animated=bool(banner.startswith('a_') and (status=='verified' or exception))
    url='https://cdn.discordapp.com/banners/'+uid+'/'+banner+('.gif' if animated else '.png')+'?size=1024' if banner else ''
    return {'banner_url':'/api/profile-banner?v='+digest(url)[:20] if url else '', 'banner_animated':animated,'nitro_status':status,'banner_animation_exception':exception,'cdn_url':url}
def serve_banner(h,c,u,one):
    link=one(c,'SELECT discord_id FROM discord_links WHERE user_id=?',(u['id'],))
    raw=None;mime='image/png'
    if link:
        details=banner_details(c,link['discord_id'],one)
        url=details['cdn_url']
        if url:
            try:
                with urlopen(Request(url,headers={'User-Agent':'MDPD-ACRP-Portal/1.0'}),timeout=8) as r:
                    if urlparse(r.geturl()).hostname!='cdn.discordapp.com':raise ValueError()
                    data=r.read(10000001)
                if len(data)>10000000:raise ValueError()
                with Image.open(io.BytesIO(data)) as im:
                    if im.width*im.height>8000000:raise ValueError()
                    if details['banner_animated'] and im.format=='GIF':
                        # Preserve original verified Discord animation, never uploaded or user-supplied URLs.
                        raw=data;mime='image/gif'
                    else:
                        out=io.BytesIO();im.convert('RGB').save(out,format='PNG');raw=out.getvalue()
            except (OSError,ValueError,Image.DecompressionBombError):pass
    if raw is None:
        h.send_response(404);h.send_header('Content-Length','0');h.end_headers();return
    h.send_response(200);h.send_header('Content-Type',mime);h.send_header('Content-Length',str(len(raw)));h.send_header('Cache-Control','private, no-store');h.send_header('X-Content-Type-Options','nosniff');h.end_headers();h.wfile.write(raw)
def state(c,u,s,levels,one,rows):
    link=one(c,'SELECT discord_id,linked_at FROM discord_links WHERE user_id=?',(u['id'],))
    out={'configured':ready(),'linked':link,'session_rank':s.get('discord_rank'),'role_ids':s.get('discord_role_ids',[]),'avatar_url':''}
    custom=one(c,'SELECT version FROM profile_avatars WHERE user_id=?',(u['id'],))
    out['avatar_source']='custom' if custom else 'discord' if link else 'default'
    if custom:out['avatar_url']='/api/profile-avatar?v='+custom['version']
    elif link:
        try:
            url=avatar_url(member(link['discord_id']))
            if url:out['avatar_url']='/api/profile-avatar?v='+digest(url)[:20]
        except DiscordError:pass
    out.update({'banner_url':'','banner_animated':False,'nitro_status':'unverified'})
    if link:
        profile=banner_details(c,link['discord_id'],one);profile.pop('cdn_url',None);out.update(profile)
    if u['level']>=5 and levels.get(u['rank'],-1)>=5:
        out['provisioning']=dict(SYNC_STATUS)
        out['bindings']=bindings(c)
        out['links']=rows(c,'SELECT user_id,discord_id,linked_at FROM discord_links')
        cfg=config();out['bot_invite']='https://discord.com/oauth2/authorize?'+urlencode({'client_id':cfg['CLIENT_ID'],'scope':'bot','permissions':'1','guild_id':cfg['GUILD_ID'],'disable_guild_select':'true'}) if snow(cfg['CLIENT_ID']) and snow(cfg['GUILD_ID']) else ''
    return out
def command(u,levels):return u['level']>=5 and levels.get(u['rank'],-1)>=5
def mutate(a,c,u,d,levels,require,one,integer,target,can_manage,audit,now):
    require(command(u,levels),'Captain+ only.',403)
    try:
        if a=='discord-roles':
            rs=role_catalog(fresh=bool(d.get('refresh')));g=bot(guild_path());mp=mapping(levels,rs,c)
            require(isinstance(rs,list),'Discord role list unavailable.',502)
            return {'guild':g.get('name','Discord server'),'roles':[{'id':r['id'],'name':r['name'],'position':r['position'],'managed':r.get('managed',False),'rank':mp.get(r['id']),'level':levels.get(mp.get(r['id'])),'permissions':str(r.get('permissions','0')),'mapping_source':('Saved binding' if r['id'] in bindings(c).values() else 'Manual ID' if r['id'] in manual_mapping(levels) else 'Auto-detected') if r['id'] in mp else 'Unmapped'} for r in sorted(rs,key=lambda r:r['position'],reverse=True)]}
        if a=='discord-role-binding':
            require(u['rank']=='Chief' and u['level']==7,'Chief only: role bindings control access.',403)
            save_binding(c,d.get('rank'),d.get('role_id',''),levels,str(u['id']));audit(c,u,'Discord role binding changed',str(d.get('rank')));return {'ok':True}
        if a in ('discord-bind','discord-unbind'):
            t=target(c,integer(d,'target_id'));require(t['id']!=u['id'] and can_manage(u,t),'Account outside your command authority.',403)
            if a=='discord-bind':
                uid=d.get('discord_id');require(snow(uid),'Enter the numeric Discord user ID.',400)
                require(t['active'],'Account inactive.',400)
                verify_guild();member(uid,fresh=True)
                require(not one(c,'SELECT user_id FROM discord_links WHERE user_id=? OR discord_id=?',(t['id'],uid)),'Account or Discord identity already linked.',409)
                c.execute('INSERT INTO discord_links VALUES(?,?,?)',(t['id'],uid,now()));audit(c,u,'Discord account assigned',t['username']+' / '+uid)
            else:
                c.execute('DELETE FROM discord_links WHERE user_id=?',(t['id'],));c.execute('DELETE FROM sessions WHERE user_id=? AND token IN (SELECT token FROM discord_sessions)',(t['id'],));audit(c,u,'Discord account unlinked',t['username'])
            return {'ok':True}
        require(False,'Unknown Discord action.',404)
    except DiscordError as e:require(False,str(e),502)

def dpd_role_rebrand():
    roles=role_catalog(fresh=True)
    guild=config()['GUILD_ID']
    me=bot('/users/@me')
    member_data=bot(guild_path()+'/members/'+me['id'])
    mine=set(member_data.get('roles',[]))
    top=max((r.get('position',0) for r in roles if r['id'] in mine),default=0)
    names={r['name'].casefold() for r in roles}
    done=skipped=failed=0
    for r in roles:
        old=r['name']
        new=re.sub(r'miami[ -]dade','Dallas',old,flags=re.I)
        new=re.sub(r'(?<![A-Za-z0-9])MDPD(?![A-Za-z0-9])','DPD',new,flags=re.I)
        if new==old:continue
        if r.get('managed') or r['id']==guild or r.get('position',0)>=top or new.casefold() in names:
            skipped+=1;print('[DPD] Role skipped: '+old,flush=True);continue
        try:
            result=bot(guild_path()+'/roles/'+r['id'],method='PATCH',data={'name':new})
            if result.get('id')!=r['id'] or result.get('name')!=new:raise DiscordError('Role update not verified')
            names.add(new.casefold());done+=1
            print('[DPD] Role renamed: '+old+' -> '+new,flush=True)
        except DiscordError:
            failed+=1;print('[DPD] Role rename failed: '+old,flush=True)
        time.sleep(1)
    with CACHE_LOCK:ROLE_CACHE.clear()
    print('[DPD] Role rebrand summary: '+json.dumps({'renamed':done,'skipped':skipped,'failed':failed}),flush=True)
