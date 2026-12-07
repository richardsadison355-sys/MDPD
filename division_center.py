"""Discord-authorized division document center for fictional ACRP."""
from io import BytesIO
from html import escape
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, white
import discord_auth
import json
import division_access_docs
from mdpd_branding import draw_logo

DIVISIONS={
 'k9':('K9 Division','★》MDPD K9《★'),
 'air-marine':('Air & Marine Division','★》MDPD Air/Marine Division 《★'),
 'swat':('SWAT Division','★》MDPD Swat Division《★'),
 'traffic':('Traffic Division','★》MDPD Traffic Unit《★'),
 'fto':('Field Training Division','★》MDPD FTO Division《★'),
}
FORMS={
 'application':('Membership application',['Personnel name','Call sign / departmental rank','Discord username','Relevant roleplay experience','Reason for applying','Availability','Applicant signature / date','Command decision']),
 'training':('Training and certification record',['Personnel name','Call sign','Instructor name','Training date','Training module','Evaluation outcome','Follow-up requirements','Instructor signature / date']),
 'evaluation':('Personnel evaluation',['Personnel name','Call sign','Evaluator name','Evaluation date','Professionalism / communication','Documentation / attendance','Improvement plan','Evaluator signature / date']),
 'report':('Division activity report',['Personnel name','Call sign','Date / shift','Roleplay event reference','Activity summary','Outcome','Follow-up','Supervisor signature / date']),
 'equipment':('Vehicle and equipment authorization',['Personnel name','Call sign','Requested vehicle / equipment','Reason for request','Training verification','Restrictions / conditions','Approval decision','Approver signature / date']),
 'handbook':('Handbook review and acknowledgment',['Personnel name','Call sign','Handbook version','Review date','Questions / clarification','Acknowledgment','Member signature / date','Reviewer signature / date']),
 'sop':('SOP review and acknowledgment',['Personnel name','Call sign','SOP version','Review date','Questions / clarification','Acknowledgment','Member signature / date','Reviewer signature / date']),
}
def role_key(name):
    return ' '.join(name.split())
def match_roles(catalog,ids):
    ids=set(ids)
    def unique(name):
        candidates=[r for r in catalog if role_key(r['name'])==role_key(name) and not r.get('managed')]
        return candidates[0] if len(candidates)==1 else None
    upper=unique('★》Miami-Dade Police Department《★')
    lower=unique('—— MDPD Division’s ——')
    # Require both configured separators; deny ambiguous or missing role boundaries.
    if upper and lower:
        if upper.get('position',0)<=lower.get('position',0):return [],[]
        bounded=[r for r in catalog if lower['position']<r.get('position',0)<upper['position']]
    else:
        return [],[]
    allowed=[]
    for key,(_,name) in DIVISIONS.items():
        role=unique(name)
        if role and role in bounded and role['id'] in ids:allowed.append(key)
    assigned=[{'name':r['name'],'id':r['id'],'position':r.get('position',0)} for r in sorted(bounded,key=lambda x:x.get('position',0),reverse=True) if r['id'] in ids and (upper and lower or any(role_key(r['name'])==role_key(v[1]) for v in DIVISIONS.values())) and not r.get('managed')]
    return allowed,assigned
def command_clearance(u,levels):
    # u is the authenticated server-side account, already capped by Discord
    # session validation when linked. Never use client-provided rank or roles.
    return bool(u and not u.get('must_change') and not u.get('must_complete_profile')
                and u.get('active',1) and u.get('level',-1)>=levels.get('Captain',5)
                and levels.get(u.get('rank'),-1)>=levels.get('Captain',5))
def recruitment_eligible(u,levels):
    minimum=levels.get('Officer',2)
    return bool(u and u.get('active',1) and not u.get('must_change') and not u.get('must_complete_profile')
                and u.get('level',-1)>=minimum and levels.get(u.get('rank'),-1)>=minimum)
MANUAL_COMMAND_RANKS={'Police Commander','Commander','Deputy Chief','Deputy Chief of Police','Assistant Chief','Assistant Chief of Police','Chief','Chief of Police'}
LT_PLUS_RANKS=MANUAL_COMMAND_RANKS|{'LT','Lieutenant','Police Lieutenant','Captain','Police Captain'}
def manual_migrate(c):
    c.execute("""CREATE TABLE IF NOT EXISTS division_manual_access(
        user_id INTEGER PRIMARY KEY REFERENCES users(id), divisions TEXT NOT NULL,
        updated_by INTEGER NOT NULL, updated_at TEXT NOT NULL)""")
def active_account(u):
    return bool(u and u.get('active',1) and not u.get('deleted') and not u.get('must_change') and not u.get('must_complete_profile'))
def assignment_limit(u,levels):
    threshold=levels.get('LT',4)
    return len(DIVISIONS) if u.get('rank') in LT_PLUS_RANKS and u.get('level',-1)>=threshold and levels.get(u.get('rank'),-1)>=threshold else 2
def can_manage_assignments(u,levels):
    return command_clearance(u,levels) and not u.get('deleted') and u.get('rank') in MANUAL_COMMAND_RANKS
def manual_selection(c,user_id):
    # Pre-migration databases continue to use Discord/application authorization.
    table=c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='division_manual_access'").fetchone()
    if not table or table[0]!='division_manual_access':return None
    row=c.execute('SELECT divisions FROM division_manual_access WHERE user_id=?',(user_id,)).fetchone()
    if row is None:return None
    try:
        values=json.loads(row[0])
        if not isinstance(values,list):return []
        return list(dict.fromkeys(k for k in values if isinstance(k,str) and k in DIVISIONS))
    except (ValueError,TypeError):return []
def management_state(c,u,levels):
    if not can_manage_assignments(u,levels):return {'allowed':False}
    accounts=[]
    for row in c.execute("""SELECT p.id,p.username,p.display_name,p.rank,p.level,p.active,
        m.divisions AS manual_json FROM users p LEFT JOIN division_manual_access m ON m.user_id=p.id
        WHERE p.deleted=0 ORDER BY p.username COLLATE NOCASE"""):
        a=dict(row);selection=manual_selection(c,a['id']) if a['manual_json'] is not None else None
        limit=assignment_limit(a,levels)
        accounts.append({'id':a['id'],'username':a['username'],'display_name':a['display_name'],'rank':a['rank'],'active':bool(a['active']),'limit':limit,'manual':selection is not None,'divisions':(selection or [])[:limit]})
    return {'allowed':True,'catalog':[{'id':key,'name':v[0]} for key,v in DIVISIONS.items()],'accounts':accounts}
def set_assignment(c,u,d,levels,require,audit,now):
    require(can_manage_assignments(u,levels),'Police Commander+ required to manage division access.',403)
    try:uid=int(d.get('id',''))
    except (TypeError,ValueError):uid=0
    row=c.execute('SELECT id,username,rank,level,active,deleted FROM users WHERE id=?',(uid,)).fetchone()
    require(row is not None and not row['deleted'],'Personnel account not found.',404)
    require(bool(row['active']),'Enable this account before changing division access.',400)
    target=dict(row);mode=d.get('mode')
    require(mode in ('manual','automatic'),'Invalid division access mode.',400)
    if mode=='automatic':
        c.execute('DELETE FROM division_manual_access WHERE user_id=?',(uid,))
        audit(c,u,'Division access restored to automatic',target['username'])
    else:
        keys=d.get('divisions')
        require(isinstance(keys,list) and all(isinstance(k,str) and k in DIVISIONS for k in keys),'Choose valid divisions.',400)
        require(len(set(keys))==len(keys),'Duplicate division selection.',400)
        limit=assignment_limit(target,levels)
        require(len(keys)<=limit,'This rank may have at most '+str(limit)+' divisions. Lieutenant+ may access all five.',400)
        c.execute("""INSERT INTO division_manual_access(user_id,divisions,updated_by,updated_at)
            VALUES(?,?,?,?) ON CONFLICT(user_id) DO UPDATE SET divisions=excluded.divisions,
            updated_by=excluded.updated_by,updated_at=excluded.updated_at""",(uid,json.dumps(keys),u['id'],now()))
        audit(c,u,'Division access updated',target['username']+' | '+(', '.join(keys) if keys else 'No divisions'))
    return management_state(c,u,levels)
def approved_divisions(c,u):
    # Acceptance is account-specific. Never accept a client-supplied status.
    return [r[0] for r in c.execute("SELECT DISTINCT division FROM division_applications WHERE user_id=? AND status='Approved'",(u['id'],)).fetchall() if r[0] in DIVISIONS]
def access(c,u,levels,fresh=False):
    if not active_account(u):return [],[],False
    manual=manual_selection(c,u['id'])
    if manual is not None:
        return manual[:assignment_limit(u,levels)],[],False
    if not recruitment_eligible(u,levels):return [],[],False
    accepted=approved_divisions(c,u)
    link=c.execute('SELECT discord_id FROM discord_links WHERE user_id=?',(u['id'],)).fetchone()
    if not link:return [],[],False
    try:
        member=discord_auth.member(link[0],fresh=fresh)
        if member.get('user',{}).get('bot'):return [],[],False
        rank=discord_auth.rank_for(member,levels,c)
        capped=discord_auth.cap_user(u,rank,levels)
        if not recruitment_eligible(capped,levels):return [],[],False
        assigned,roles=match_roles(discord_auth.role_catalog(fresh=fresh),member['roles'])
        # Even command accounts must hold the corresponding Discord division role.
        # Command review authority is independent of division membership.
        allowed=assigned if command_clearance(capped,levels) else [key for key in assigned if key in accepted]
        return allowed[:assignment_limit(capped,levels)],roles,True
    except discord_auth.DiscordError:
        return [],[],False
def state(c,u,levels,fresh=False):
    person=dict(u) if u else {}
    allowed,roles,verified=access(c,person,levels,fresh=fresh)
    manual=active_account(person) and manual_selection(c,person['id']) is not None
    eligible=recruitment_eligible(person,levels)
    return {'eligible':eligible or bool(allowed),'manual':bool(manual),'limit':assignment_limit(person,levels),'catalog':[{'id':key,'name':v[0]} for key,v in DIVISIONS.items() if eligible or key in allowed],'command':command_clearance(person,levels),'verified':verified,'roles':roles,'divisions':[{'id':key,'name':DIVISIONS[key][0],'sop_sections': [division_access_docs.POLICIES[key]]+division_access_docs.EXTRA[key], 'forms':[{'id':k,'title':v[0]} for k,v in FORMS.items()]+[{'id':k,'title':v} for k,v in division_access_docs.DOCUMENTS.items()]} for key in allowed]}
def pdf(key,form):
    division=DIVISIONS[key][0]
    title,fields=FORMS[form]
    out=BytesIO()
    p=canvas.Canvas(out,pagesize=(612,792))
    p.setTitle('MDPD - '+division+' - '+title)
    green=HexColor('#103b2b');gold=HexColor('#d4af52');ink=HexColor('#21352b');line=HexColor('#c9d6ce')
    p.setFillColor(green);p.rect(0,640,612,152,fill=1,stroke=0)
    p.setFillColor(white);p.roundRect(495,689,70,70,6,fill=1,stroke=0);draw_logo(p,500,694,60)
    p.setFillColor(gold);p.rect(42,665,68,4,fill=1,stroke=0)
    p.setFont('Helvetica-Bold',10);p.drawString(42,755,'ATLANTIC COAST ROLEPLAY / OFFICE OF COMMAND STAFF')
    p.setFillColor(white);p.setFont('Helvetica-Bold',22);p.drawString(42,719,'Miami-Dade Police Department')
    p.setFont('Helvetica',13);p.drawString(42,692,division)
    p.setFillColor(ink);p.setFont('Helvetica-Bold',21);p.drawString(42,602,title)
    p.setFont('Helvetica',10);p.drawString(42,581,'Fill in this form and save or print a copy for your division supervisor.')
    p.drawString(42,566,'Template only - not an approval, certification, or official real-world record.')
    for i,label in enumerate(fields):
        y=532-i*56
        p.setFillColor(ink);p.setFont('Helvetica-Bold',10);p.drawString(42,y,label)
        p.acroForm.textfield(name='field_'+str(i),tooltip=label,x=42,y=y-35,width=528,height=27,borderColor=line,fillColor=HexColor('#f3f7f4'),textColor=ink,borderWidth=1,fontName='Helvetica',fontSize=10,forceBorder=True,maxlen=180)
    p.setStrokeColor(line);p.line(42,65,570,65)
    p.setFont('Helvetica',9);p.setFillColor(ink);p.drawString(42,49,'ACRP / FICTIONAL ROLEPLAY ONLY');p.drawRightString(570,49,'DIVISION FORMS  |  01')
    p.showPage();p.save();return out.getvalue()
def serve(handler,c,u,levels,path,require):
    parts=path.split('/')
    require(len(parts)==5 and parts[3] in DIVISIONS and parts[4].endswith('.pdf'),'Document not found.',404)
    key,form=parts[3],parts[4][:-4]
    require(form in FORMS or form in division_access_docs.DOCUMENTS,'Document not found.',404)
    require(u,'Sign in required.',401)
    allowed,_,_=access(c,dict(u),levels,fresh=True)
    require(key in allowed,'Division access restricted. A manual command assignment or approved automatic access is required.',403)
    data=division_access_docs.make_pdf(key,DIVISIONS[key][0],form) if form in division_access_docs.DOCUMENTS else pdf(key,form)
    handler.send_response(200)
    handler.send_header('Content-Type','application/pdf')
    handler.send_header('Content-Disposition','inline; filename="MDPD-'+key+'-'+form+'.pdf"')
    handler.send_header('Cache-Control','private, no-store')
    handler.send_header('X-Content-Type-Options','nosniff')
    handler.send_header('Content-Length',str(len(data)))
    handler.end_headers();handler.wfile.write(data)

def render_center(data,selected=None):
    roles=data['roles']
    groups=[]
    for div in data['divisions']:
        if selected and div['id']!=selected:continue
        cards=[]
        for form in div['forms']:
            url='/api/division-pdf/'+div['id']+'/'+form['id']+'.pdf'
            cards.append('<article><span class="pdf">PDF</span><div><strong>'+escape(form['title'])+'</strong><p>'+('Read-only division reference' if form['id'] in division_access_docs.DOCUMENTS else 'Fillable PDF template')+'</p><a href="'+url+'" target="_blank" rel="noopener">Open / print</a> &nbsp; <a href="'+url+'" download>Download</a></div></article>')
        groups.append('<section><div class="sectionhead"><h2>'+escape(div['name'])+'</h2><span class="authorized">Authorized</span></div>'+('<p><a href="/api/division-list">Back to Division List</a></p>' if selected else '<p><a href="/api/division-list/'+div['id']+'">Open '+escape(div['name'])+'</a></p>')+'<div class="grid">'+''.join(cards)+'</div></section>')
    message='COMMAND ASSIGNED ACCESS · Only the selected website divisions are available.' if data.get('manual') else 'COMMAND CLEARANCE · Division documents require your matching Discord division role.' if data.get('command') else ('Only divisions with both an approved application and a matching Discord role are shown.' if data['verified'] else 'Apply from the Division List. Link Discord and obtain the matching division role after approval.')
    assigned=''.join('<li>'+escape(r['name'])+'</li>' for r in roles)
    return '''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Division List | MDPD</title><style>
    *{box-sizing:border-box}body{margin:0;background:#f3f6f4;color:#183b29;font:15px/1.55 system-ui,-apple-system,sans-serif}header{background:#103b2b;color:#fff;padding:24px 5%;border-bottom:4px solid #d4af52}header p{color:#e5d8aa;letter-spacing:.06em;font-size:11px;font-weight:700;margin:0}h1{margin:7px 0;font-size:clamp(24px,5vw,36px)}header a{color:#fff}main{max-width:1100px;margin:24px auto;padding:0 16px}section,.notice{background:#fff;border:1px solid #d5dfd7;border-radius:12px;padding:18px;margin-bottom:16px}h2{font-size:20px;margin:0}.sectionhead{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-bottom:16px}.authorized{font-size:12px;color:#23573d}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,250px),1fr));gap:12px}article{display:flex;align-items:flex-start;gap:12px;padding:14px;border:1px solid #d5dfd7;border-radius:9px}article p{font-size:13px;color:#52695c;margin:5px 0}.pdf{background:#e5eee7;font-size:11px;font-weight:700;padding:6px;border-radius:5px}a{color:#205b3c;font-weight:600}li{overflow-wrap:anywhere}footer{text-align:center;color:#52695c;font-size:12px;padding:20px}.notice p{margin:0 0 8px}
    </style></head><body><header><p>ATLANTIC COAST RP · OFFICE OF COMMAND STAFF</p><h1>Division List</h1><a href="/">Back to personnel portal</a></header><main><div class="notice"><p>'''+escape(message)+'''</p>'''+('<details><summary>Verified Discord division roles</summary><ul>'+assigned+'</ul></details>' if roles else '')+('' if data['verified'] or data.get('command') or data.get('manual') else '<p><a href="/api/discord/link">Link Discord</a> · <a href="https://discord.gg/Qcabk5txbw">Join ACRP</a></p>')+'''</div>'''+(''.join(groups) or '<section><h2>No authorized division documents</h2><p>Submit an application from the relevant division tile in the personnel portal.</p></section>')+'''</main><footer>MDPD · Fictional roleplay documents only</footer></body></html>'''
def serve_center(handler,c,u,levels,require,selected=None):
    require(u,'Sign in required.',401)
    data=state(c,u,levels,fresh=True)
    if selected:require(selected in {x['id'] for x in data['divisions']},'Division access restricted.',403)
    body=render_center(data,selected).encode('utf-8')
    handler.send_response(200)
    handler.send_header('Content-Type','text/html; charset=utf-8')
    handler.send_header('Cache-Control','private, no-store')
    handler.send_header('X-Content-Type-Options','nosniff')
    handler.send_header('Content-Security-Policy',"default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; frame-ancestors 'none'; form-action 'none'")
    handler.send_header('Content-Length',str(len(body)))
    handler.end_headers()
    handler.wfile.write(body)

def serve_detail(handler,c,u,levels,path,require):
    require(u,'Sign in required.',401)
    key=path.rsplit('/',1)[-1]
    require(path=='/api/division-list/'+key and key in DIVISIONS,'Division not found.',404)
    return serve_center(handler,c,u,levels,require,selected=key)
