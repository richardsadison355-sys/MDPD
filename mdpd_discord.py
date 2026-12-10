"""Portal-authoritative Discord synchronization."""
import os,hmac,hashlib,secrets,time,json,re,sqlite3,logging
from html import escape
from urllib.parse import parse_qs

def tables(c):
    c.execute('CREATE TABLE IF NOT EXISTS discord_links(user_id INTEGER PRIMARY KEY REFERENCES users(id),discord_id TEXT NOT NULL UNIQUE,linked_at TEXT NOT NULL)')
    c.execute('CREATE TABLE IF NOT EXISTS discord_sync_codes(discord_id TEXT PRIMARY KEY,code_hash TEXT UNIQUE NOT NULL,expires INTEGER NOT NULL)')
def digest(code):
    return hashlib.sha256(code.encode()).hexdigest()
def page(h,message,status=200,csrf=None,linked=False):
    form=''
    if csrf is not None:
        form='<form method="post"><input type="hidden" name="csrf" value="'+escape(csrf,quote=True)+'">'
        form+=('<button name="action" value="unlink">Unlink Discord</button>' if linked else '<label>Private one-time code <input name="code" required maxlength="64" autocomplete="off"></label><button name="action" value="link">Link account</button>')+'</form>'
    body=('<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>MDPD Discord Link</title><style>body{background:#101826;color:#edf3fa;font:16px system-ui;padding:32px}main{max-width:480px;margin:8vh auto;background:#19273b;padding:28px;border-radius:18px}input,button{display:block;padding:12px;margin:12px 0}a{color:#9dd4ff}</style><main><h1>MDPD Discord account link</h1><p>'+escape(message)+'</p>'+form+'<a href="/">Return to personnel portal</a></main>').encode()
    h.send_response(status)
    for k,v in [('Content-Type','text/html; charset=utf-8'),('Content-Length',str(len(body))),('Cache-Control','no-store'),('X-Content-Type-Options','nosniff'),('Referrer-Policy','no-referrer'),('Content-Security-Policy',"default-src 'none'; style-src 'unsafe-inline'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'")]:h.send_header(k,v)
    h.end_headers();h.wfile.write(body)
def body(h):
    n=int(h.headers.get('Content-Length','0'))
    if not 0<n<=4096:raise ValueError()
    return h.rfile.read(n).decode()
def handle(h,method,path,db,levels):
    prefix='/api/discord-sync/'
    if path!='/discord-link' and not path.startswith(prefix):return False
    api=path.startswith(prefix)
    try:
        key=os.environ.get('MDPD_DISCORD_SYNC_SECRET','').strip()
        if len(key)<32:raise RuntimeError('Integration secret missing or too short')
        if api:
            if not hmac.compare_digest(h.headers.get('Authorization','').encode(),('Bearer '+key).encode()):
                h.reply({'error':'Unauthorized'},401);return True
            if path==prefix+'announcement' and method=='POST':
                import discord_auth as auth
                import division_center
                if h.headers.get('Content-Type','').split(';')[0]!='application/json':raise ValueError()
                d=json.loads(body(h))
                actor,interaction=d.get('actor'),d.get('interaction')
                title,message=d.get('title'),d.get('message')
                if d.get('guild_id')!=auth.config()['GUILD_ID'] or not all(auth.snow(x) for x in (actor,interaction)):
                    h.reply({'error':'Invalid guild or command member.'},403);return True
                if not isinstance(title,str) or not isinstance(message,str) or not 1<=len(title.strip())<=100 or not 1<=len(message.strip())<=1500:
                    h.reply({'error':'Enter a title (1–100 characters) and announcement (1–1500 characters).'},400);return True
                try:
                    live=auth.member(actor,fresh=True)
                    with db() as c:
                        tables(c)
                        c.execute('CREATE TABLE IF NOT EXISTS discord_announcement_receipts(interaction TEXT PRIMARY KEY, actor TEXT NOT NULL, announcement_id INTEGER NOT NULL)')
                        c.execute('BEGIN IMMEDIATE')
                        local=c.execute('SELECT u.* FROM discord_links l JOIN users u ON u.id=l.user_id WHERE l.discord_id=? AND u.active=1 AND u.deleted=0',(actor,)).fetchone()
                        if not local:
                            h.reply({'error':'Link your active personnel account first.'},403);return True
                        u=auth.cap_user(dict(local),auth.rank_for(live,levels,c),levels)
                        if not division_center.command_clearance(u,levels) or u.get('must_change') or u.get('must_complete_profile'):
                            h.reply({'error':'Verified Captain+ Command Staff with completed account setup required.'},403);return True
                        prior=c.execute('SELECT actor,announcement_id FROM discord_announcement_receipts WHERE interaction=?',(interaction,)).fetchone()
                        if prior:
                            if prior['actor']!=actor:
                                h.reply({'error':'Conflicting command receipt.'},409);return True
                            result={'announcement_id':prior['announcement_id'],'duplicate':True}
                        else:
                            h.mutate(c,u,'announcement-save',{'title':title.strip(),'body':message.strip()},{})
                            row=c.execute('SELECT id FROM announcements ORDER BY id DESC LIMIT 1').fetchone()
                            aid=row['id']
                            c.execute('INSERT INTO discord_announcement_receipts VALUES(?,?,?)',(interaction,actor,aid))
                            result={'announcement_id':aid,'duplicate':False}
                except auth.DiscordError:
                    h.reply({'error':'Unable to verify your current Discord rank.'},403);return True
                except Exception as e:
                    if hasattr(e,'status') and hasattr(e,'msg'):
                        h.reply({'error':str(e.msg)},int(e.status));return True
                    raise
                h.reply(result);return True
            if path==prefix+'discipline' and method=='POST':
                import discord_auth as auth
                if h.headers.get('Content-Type','').split(';')[0]!='application/json':raise ValueError()
                d=json.loads(body(h))
                actor,member_id,interaction=(d.get(k) for k in ('actor','member','interaction'))
                action=d.get('action')
                reason=d.get('reason')
                if d.get('guild_id')!=auth.config()['GUILD_ID'] or not all(auth.snow(x) for x in (actor,member_id,interaction)):
                    h.reply({'error':'Invalid guild, actor or target.'},403);return True
                if action not in ('strike','remove') or not isinstance(reason,str) or not 1<=len(reason.strip())<=1000:raise ValueError()
                reason=reason.strip()
                self_test=actor==member_id
                try:
                    live=auth.member(actor,fresh=True)
                    auth.member(member_id,fresh=True)
                    with db() as c:
                        tables(c)
                        c.execute('CREATE TABLE IF NOT EXISTS discord_discipline_receipts(interaction TEXT PRIMARY KEY,actor TEXT NOT NULL,member TEXT NOT NULL,action TEXT NOT NULL,receipt TEXT NOT NULL)')
                        c.execute('BEGIN IMMEDIATE')
                        lookup=lambda uid:c.execute('SELECT u.* FROM discord_links l JOIN users u ON u.id=l.user_id WHERE l.discord_id=? AND u.active=1 AND u.deleted=0',(uid,)).fetchone()
                        a=lookup(actor);t=lookup(member_id)
                        if not a or not t:
                            h.reply({'error':'Both members need active linked personnel accounts.'},409);return True
                        u=auth.cap_user(dict(a),auth.rank_for(live,levels,c),levels)
                        # Require actual department rank; Discord administrator alone is not sufficient.
                        import division_center,audit_purge
                        allowed=division_center.command_clearance(u,levels) if action=='strike' else audit_purge.allowed(u,levels)
                        if not allowed or (self_test and not audit_purge.allowed(u,levels)):
                            h.reply({'error':'Commander+ required for self-tests and removal; Captain+ required to issue strikes to others.'},403);return True
                        previous=c.execute('SELECT * FROM discord_discipline_receipts WHERE interaction=?',(interaction,)).fetchone()
                        if previous:
                            if (previous['actor'],previous['member'],previous['action'])!=(actor,member_id,action):
                                h.reply({'error':'Conflicting command receipt.'},409);return True
                            receipt=json.loads(previous['receipt']);receipt['duplicate']=True
                        else:
                            if action=='strike':
                                if self_test:
                                    issued=int(time.time())
                                    c.execute('INSERT INTO discipline(user_id,issuer_id,kind,reason,policy,corrective,issued,expires) VALUES(?,?,?,?,?,?,?,?)',(t['id'],u['id'],'Strike','[OFFICIAL SELF-TEST] '+reason,'DISCORD_SELF_TEST','Remove after testing',issued,issued+7776000))
                                else:
                                    h.mutate(c,u,'discipline-create',{'target_id':t['id'],'kind':'Strike','reason':reason},{})
                                strike=c.execute("SELECT id,expires FROM discipline WHERE user_id=? AND issuer_id=? AND kind='Strike' ORDER BY id DESC LIMIT 1",(t['id'],u['id'])).fetchone()
                                sid=strike['id']
                                # The Discord command delivers the full notice itself; avoid duplicate generic notices.
                                c.execute('DELETE FROM division_notice_queue WHERE strike_id=?',(sid,))
                                c.execute('INSERT INTO audit(actor,action,detail,created) VALUES(?,?,?,datetime(\'now\'))',(u['username'],'Discord self-test strike issued' if self_test else 'Discord strike issued',f'DISC-{sid} | member {t["id"]}'))
                            else:
                                matches=c.execute("SELECT id FROM discipline WHERE user_id=? AND kind='Strike' AND expires>? ORDER BY id DESC",(t['id'],int(time.time()))).fetchall()
                                ids=[row['id'] for row in matches]
                                if self_test:
                                    ids=[row['id'] for row in c.execute("SELECT id FROM discipline WHERE user_id=? AND issuer_id=? AND kind='Strike' AND policy='DISCORD_SELF_TEST' AND expires>? ORDER BY id DESC",(t['id'],u['id'],int(time.time())))]
                                sid=d.get('record_id')
                                if sid is None and len(ids)==1:sid=ids[0]
                                if sid is None:
                                    h.reply({'error':'No active strikes.' if not ids else 'Multiple active strikes: specify record_id ('+', '.join(map(str,ids))+').'},409);return True
                                if type(sid) is not int or sid not in ids:
                                    h.reply({'error':'Active strike not found for this member.'},404);return True
                                if self_test:
                                    c.execute("DELETE FROM discipline WHERE id=? AND user_id=? AND issuer_id=? AND policy='DISCORD_SELF_TEST' AND kind='Strike'",(sid,u['id'],u['id']))
                                    c.execute('INSERT INTO audit(actor,action,detail,created) VALUES(?,?,?,datetime(\'now\'))',(u['username'],'Discord self-test strike removed',f'DISC-{sid} | Reason: {reason}'))
                                else:
                                    h.mutate(c,u,'discipline-remove',{'id':sid,'reason':reason,'confirm':'yes'},{})
                                c.execute('DELETE FROM division_notice_queue WHERE strike_id=?',(sid,))
                            count=c.execute("SELECT count(*) FROM discipline WHERE user_id=? AND kind='Strike' AND expires>?",(t['id'],int(time.time()))).fetchone()[0]
                            receipt={'record_id':sid,'active_strikes':count,'action':action,'duplicate':False,'self_test':self_test}
                            c.execute('INSERT INTO discord_discipline_receipts VALUES(?,?,?,?,?)',(interaction,actor,member_id,action,json.dumps(receipt)))
                except auth.DiscordError:
                    h.reply({'error':'Unable to verify current Discord membership or rank.'},403);return True
                except Exception as e:
                    if hasattr(e,'status') and hasattr(e,'msg'):
                        h.reply({'error':str(e.msg)},int(e.status));return True
                    raise
                h.reply(receipt);return True
            if path==prefix+'custom-commands' and method in ('GET','POST'):
                import discord_auth as auth
                guild=auth.config()['GUILD_ID']
                if not auth.snow(guild):raise ValueError()
                with db() as c:
                    c.execute('CREATE TABLE IF NOT EXISTS discord_custom_commands(guild_id TEXT NOT NULL,name TEXT NOT NULL,spec TEXT NOT NULL,PRIMARY KEY(guild_id,name))')
                    if method=='POST':
                        if h.headers.get('Content-Type','').split(';')[0]!='application/json':raise ValueError()
                        d=json.loads(body(h));actor=d.get('actor')
                        if d.get('guild_id')!=guild or not auth.snow(actor):h.reply({'error':'Wrong guild or administrator'},403);return True
                        if str(auth.bot(auth.guild_path()).get('owner_id'))!=actor:h.reply({'error':'Only the Discord server owner can publish custom commands'},403);return True
                        name=d.get('name','')
                        reserved={'setup','mdpd-setup','mdpd-status','mdpd-sync','dashboard','mdpd-link','mdpd-rank','website','mdpd-portal','help','ban','kick','timeout','role','unrole','say','access-level','strike','remove-strike','announcement'}
                        if not isinstance(name,str) or not re.fullmatch(r'[a-z0-9_-]{1,32}',name) or name in reserved:raise ValueError()
                        if d.get('action')=='delete':
                            c.execute('DELETE FROM discord_custom_commands WHERE guild_id=? AND name=?',(guild,name))
                        elif d.get('action')=='save':
                            spec={k:d.get(k) for k in ('name','description','message','mode','color','visibility','role_id')}
                            if not isinstance(spec['description'],str) or not 1<=len(spec['description'])<=100:raise ValueError()
                            if not isinstance(spec['message'],str) or not 1<=len(spec['message'])<=1200:raise ValueError()
                            if spec['mode'] not in ('text','embed') or spec['visibility'] not in ('public','private') or not isinstance(spec['color'],str) or not re.fullmatch(r'[0-9a-fA-F]{6}',spec['color']):raise ValueError()
                            if spec['role_id'] and (not auth.snow(spec['role_id']) or not any(r['id']==spec['role_id'] and r['id']!=guild and not r.get('managed') for r in auth.role_catalog(fresh=True))):raise ValueError()
                            if not isinstance(spec['role_id'],str):raise ValueError()
                            c.execute('BEGIN IMMEDIATE')
                            if c.execute('SELECT COUNT(*) FROM discord_custom_commands WHERE guild_id=?',(guild,)).fetchone()[0]>=40 and not c.execute('SELECT 1 FROM discord_custom_commands WHERE guild_id=? AND name=?',(guild,name)).fetchone():raise ValueError()
                            c.execute('INSERT INTO discord_custom_commands VALUES(?,?,?) ON CONFLICT(guild_id,name) DO UPDATE SET spec=excluded.spec',(guild,name,json.dumps(spec)))
                        else:raise ValueError()
                    specs=[json.loads(r[0]) for r in c.execute('SELECT spec FROM discord_custom_commands WHERE guild_id=? ORDER BY name',(guild,))]
                h.reply({'version':1,'guild_id':guild,'commands':specs});return True
            if path==prefix+'bindings' and method in ('GET','POST'):
                import discord_auth as auth
                with db() as c:
                    auth.migrate(c)
                    if method=='POST':
                        if h.headers.get('Content-Type','').split(';')[0]!='application/json':raise ValueError()
                        d=json.loads(body(h))
                        actor=d.get('actor');guild=d.get('guild_id')
                        if guild!=auth.config()['GUILD_ID'] or not auth.snow(actor):h.reply({'error':'Wrong guild or administrator'},403);return True
                        # Recheck ownership directly, not just the dashboard session's claim.
                        g=auth.bot(auth.guild_path())
                        m=auth.member(actor,fresh=True)
                        if str(g.get('owner_id'))!=actor:h.reply({'error':'Only Discord server owner may modify bindings'},403);return True
                        try:auth.save_binding(c,d.get('rank'),d.get('role_id',''),levels,'discord:'+actor)
                        except auth.DiscordError as e:h.reply({'error':str(e)},400);return True
                    result=auth.bindings(c)
                    catalog=auth.role_catalog(fresh=True)
                    effective=auth.mapping(levels,catalog,c)
                    # Return the exact same role-ID mapping used by website OAuth and session verification.
                    role_bindings={rank:rid for rid,rank in effective.items()}
                    role_details=[{'id':r['id'],'name':r['name'],'position':r.get('position',0),'rank':effective.get(r['id']),'level':levels.get(effective.get(r['id']))} for r in catalog if not r.get('managed') and r['id']!=auth.config()['GUILD_ID'] and not auth.generated_rank_role(r,levels)]
                h.reply({'version':1,'guild_id':auth.config()['GUILD_ID'],'bindings':result,'effective_bindings':role_bindings,'roles':role_details,'role_levels':levels});return True
            if path==prefix+'roster' and method=='GET':
                with db() as c:
                    tables(c)
                    rows=c.execute('SELECT l.discord_id,u.rank,u.level FROM discord_links l JOIN users u ON u.id=l.user_id WHERE u.active=1 AND u.deleted=0').fetchall()
                    members=[dict(discord_id=r['discord_id'],rank=r['rank'],level=r['level']) for r in rows if levels.get(r['rank'])==r['level']]
                h.reply({'version':1,'role_levels':levels,'members':members});return True
            if path==prefix+'code' and method=='POST':
                if h.headers.get('Content-Type','').split(';')[0]!='application/json':raise ValueError()
                uid=str(json.loads(body(h)).get('discord_id',''))
                if not re.fullmatch(r'[0-9]{15,22}',uid):raise ValueError()
                code=secrets.token_urlsafe(18);now=int(time.time())
                with db() as c:
                    tables(c);c.execute('DELETE FROM discord_sync_codes WHERE expires<=?',(now,))
                    c.execute('INSERT OR REPLACE INTO discord_sync_codes VALUES(?,?,?)',(uid,digest(code),now+600))
                h.reply({'code':code,'expires_in':600});return True
            h.reply({'error':'Not found'},404);return True
        if method not in ('GET','POST'):page(h,'Method not allowed',405);return True
        with db() as c:
            tables(c)
            if method=='POST':c.execute('BEGIN IMMEDIATE')
            u,s=h.session(c)
            if not u or not s or u['deleted'] or not u['active']:page(h,'Sign in to the personnel portal first.',401);return True
            if u['must_change'] or u['must_complete_profile']:page(h,'Complete required account setup first.',403);return True
            linked=c.execute('SELECT discord_id FROM discord_links WHERE user_id=?',(u['id'],)).fetchone()
            csrf=s['csrf']
            if method=='GET':page(h,'Your Discord account is linked.' if linked else 'Run /mdpd-link in Discord and enter the private code.',csrf=csrf,linked=bool(linked));return True
            if h.headers.get('Content-Type','').split(';')[0]!='application/x-www-form-urlencoded':raise ValueError()
            form=parse_qs(body(h),max_num_fields=8);get=lambda k:form.get(k,[''])[0]
            if not hmac.compare_digest(get('csrf').encode(),csrf.encode()):page(h,'Session verification failed.',403);return True
            if get('action')=='unlink':
                c.execute('DELETE FROM discord_links WHERE user_id=?',(u['id'],))
                c.execute('DELETE FROM sessions WHERE user_id=? AND token IN (SELECT token FROM discord_sessions)',(u['id'],))
                c.execute("INSERT INTO audit(actor,action,detail,created) VALUES(?,?,?,datetime('now'))",(u['username'],'Discord unlinked','Personnel account'))
                c.commit();page(h,'Discord unlinked.',csrf=csrf);return True
            if get('action')!='link' or linked:page(h,'Unlink the existing account first.',409);return True
            code=get('code').strip()
            if not re.fullmatch(r'[A-Za-z0-9_-]{24}',code):raise ValueError()
            pending=c.execute('SELECT discord_id FROM discord_sync_codes WHERE code_hash=? AND expires>?',(digest(code),int(time.time()))).fetchone()
            if not pending:page(h,'Invalid or expired code.',400);return True
            if c.execute('SELECT 1 FROM discord_links WHERE discord_id=?',(pending['discord_id'],)).fetchone():page(h,'Discord account already linked.',409);return True
            c.execute('INSERT INTO discord_links VALUES(?,?,?)',(u['id'],pending['discord_id'],time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())))
            c.execute('DELETE FROM discord_sync_codes WHERE discord_id=?',(pending['discord_id'],))
            c.execute("INSERT INTO audit(actor,action,detail,created) VALUES(?,?,?,datetime('now'))",(u['username'],'Discord linked','Personnel account'))
            c.commit();page(h,'Discord linked. Rank updates on the next successful sync.',csrf=csrf,linked=True);return True
    except (ValueError,TypeError,AttributeError,sqlite3.IntegrityError):
        if api:h.reply({'error':'Invalid request'},400)
        else:page(h,'Invalid request or conflicting link.',400)
    except Exception:
        logging.exception('Discord bridge failed')
        if api:h.reply({'error':'Integration unavailable'},503)
        else:page(h,'Integration unavailable.',503)
    return True
