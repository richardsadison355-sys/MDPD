from pathlib import Path

def replace(s, old, new):
    if s.count(old) != 1:
        raise RuntimeError('Discipline update: unexpected source: '+old[:120])
    return s.replace(old,new,1)

p=Path('app.py')
s=p.read_text()
s=replace(s,"        CREATE TABLE IF NOT EXISTS promotions(",'''        CREATE TABLE IF NOT EXISTS discipline(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL REFERENCES users(id),
            issuer_id INTEGER NOT NULL REFERENCES users(id),
            kind TEXT NOT NULL CHECK(kind IN ('Write-up','Warning','Strike')),
            reason TEXT NOT NULL,
            policy TEXT NOT NULL DEFAULT '',
            corrective TEXT NOT NULL DEFAULT '',
            issued INTEGER NOT NULL,
            expires INTEGER NOT NULL CHECK(expires=issued+7776000)
        );
        CREATE INDEX IF NOT EXISTS discipline_user_expiry ON discipline(user_id,expires,kind);
        CREATE INDEX IF NOT EXISTS discipline_expiry ON discipline(expires);
        CREATE TABLE IF NOT EXISTS promotions(''')
s=replace(s,"def can_manage(u,t):",'''DISCIPLINE_RETENTION=90*24*60*60
DISCIPLINE_ERROR='Promotion denied: this member has an active disciplinary strike. Wait until all strikes expire.'
def discipline_records(c,user_id=None):
    sql="""SELECT d.*,t.display_name AS member_name,t.fivem AS member_fivem,t.rank AS member_rank,t.callsign,
        a.display_name AS issuer_name,a.fivem AS issuer_fivem
        FROM discipline d JOIN users t ON t.id=d.user_id JOIN users a ON a.id=d.issuer_id
        WHERE d.expires>?"""
    args=[int(time.time())]
    if user_id is not None:
        sql+=' AND d.user_id=?'; args.append(user_id)
    return rows(c,sql+' ORDER BY d.issued DESC,d.id DESC',args)
def active_strike(c,user_id):
    return bool(one(c,"SELECT id FROM discipline WHERE user_id=? AND kind='Strike' AND expires>? LIMIT 1",(user_id,int(time.time()))))
def require_promotion_eligible(c,user_id):
    require(not active_strike(c,user_id),DISCIPLINE_ERROR,409)
def purge_discipline():
    with db() as c:
        c.execute('PRAGMA secure_delete=ON')
        c.execute('DELETE FROM discipline WHERE expires<=?',(int(time.time()),))
def discipline_sweeper():
    while True:
        try: purge_discipline()
        except Exception: print('Discipline cleanup failed; retrying in 60 seconds.',flush=True)
        time.sleep(60)
def can_manage(u,t):''')
s=replace(s,"        return out\n    def mutate",'''        out['my_discipline']=discipline_records(c,u['id'])
        out['my_active_strikes']=sum(x['kind']=='Strike' for x in out['my_discipline'])
        if n>=5:
            allowed={x['id'] for x in out['roster'] if can_manage(u,x) and x['id']!=u['id']}
            out['discipline']=[x for x in discipline_records(c) if x['user_id'] in allowed]
        return out
    def mutate''')
s=replace(s,"        n=u['level']; name=u['username']; i=lambda:integer(d,'id')",'''        n=u['level']; name=u['username']; i=lambda:integer(d,'id')
        if a=='discipline-create':
            require(n>=5)
            t=target(c,integer(d,'target_id'))
            require(t['id']!=u['id'] and can_manage(u,t),'Member is outside your disciplinary authority.')
            require(t['active'],'Select an active member.',400)
            kind=val(d,'kind',20); require(kind in ('Write-up','Warning','Strike'),'Invalid disciplinary type.',400)
            reason=val(d,'reason',3000)
            policy=val(d,'policy',200,False)
            corrective=val(d,'corrective',2000,False)
            issued=int(time.time())
            c.execute('INSERT INTO discipline(user_id,issuer_id,kind,reason,policy,corrective,issued,expires) VALUES(?,?,?,?,?,?,?,?)',(t['id'],u['id'],kind,reason,policy,corrective,issued,issued+DISCIPLINE_RETENTION))
            return''')
s=replace(s,"            require(n>=4); t=target(c,integer(d,'target_id')); require(t['id']!=u['id'] and t['active'],'Select another active member.',400); proposed=", "            require(n>=4); t=target(c,integer(d,'target_id')); require(t['id']!=u['id'] and t['active'],'Select another active member.',400); require_promotion_eligible(c,t['id']); proposed=")
s=replace(s,"require(can_manage(u,t),'Member is outside your authority.'); new='Approved' if decision=='approve' else 'Denied'; c.execute('UPDATE promotions", "require(can_manage(u,t),'Member is outside your authority.');\n            if decision=='approve': require_promotion_eligible(c,t['id'])\n            new='Approved' if decision=='approve' else 'Denied'; c.execute('UPDATE promotions")
s=replace(s,"                if t['level']==7 and (fields[5]!=7 or not active):",'''                if ROLES.index(fields[3])>ROLES.index(t['rank']) or fields[5]>t['level']:
                    require_promotion_eligible(c,t['id'])
                if t['level']==7 and (fields[5]!=7 or not active):''')
# Use the same transaction serialization as the existing promotion API.
s=replace(s,"    init(); print(f'MDPD Atlantic Coast RP running", "    init(); purge_discipline(); threading.Thread(target=discipline_sweeper,daemon=True,name='discipline-retention').start(); print(f'MDPD Atlantic Coast RP running")
p.write_text(s)

p=Path('static/app.js'); s=p.read_text()
s=replace(s,"['Administration','Access Requests',","['Administration','Disciplinary Management','Access Requests',")
s=replace(s,"['My Profile']]}","['My Profile','My Files']]}")
s=replace(s,"n()>=5?'COMMAND CENTER':'ACCOUNT'","n()>=5?'ADMINISTRATIVE':'ACCOUNT'")
s=replace(s,"btn('Access requests','nav','Access Requests')","btn('Access requests','nav','Access Requests')+btn('Disciplinary management','nav','Disciplinary Management')")
s=replace(s,"case 'My Profile':return",'''case 'Disciplinary Management':return n()>=5?disciplineView(false):empty('Access restricted.');
case 'My Files':return disciplineView(true);
case 'My Profile':return''')
s=replace(s,"case 'promotion':modal(",'''case 'discipline-new':{
 if(n()<5)return;
 const members=S.roster.filter(t=>manage(t)&&t.active===1);
 if(!members.length){toast('No active members within your authority.',true);return}
 const kinds=['Write-up','Warning','Strike'];
 modal('Issue disciplinary record','discipline-create',select('target_id','Personnel account',members.map(t=>[t.id,t.callsign+' · '+(t.display_name||t.fivem)+' · '+t.rank]))+select('kind','Disciplinary action',kinds,kinds.includes(id)?id:'Write-up')+area('reason','Reason / incident details','','required maxlength="3000"')+field('policy','Policy reference (optional)','','text','maxlength="200"')+area('corrective','Corrective action (optional)','','maxlength="2000"'),'','Issue record','This record is attached to the selected account for 90 days. An active strike blocks promotion requests and approvals.');return;
}
case 'promotion':modal(''')
s+='''
function disciplineView(personal){
 const data=personal?(S.my_discipline||[]):(S.discipline||[]);
 const strikes=data.filter(x=>x.kind==='Strike').length;
 const counts=[['Write-ups',data.filter(x=>x.kind==='Write-up').length],['Warnings',data.filter(x=>x.kind==='Warning').length],['Active strikes',strikes]];
 const controls=personal?'':btn('Create write-up','discipline-new','Write-up','primary')+btn('Issue warning','discipline-new','Warning')+btn('Issue strike','discipline-new','Strike','danger');
 const status=personal?'<div class="card"><h3>Promotion eligibility</h3><p>'+ (strikes?tag('Denied')+' Promotion blocked by '+strikes+' active strike(s).':tag('Active')+' No active disciplinary strikes. Other promotion requirements still apply.')+'</p></div>':'';
 const filters=personal?'':'<div class="card"><div class="formgrid"><div><label for="discipline-search">Search personnel or reason</label><input id="discipline-search" placeholder="Search records"></div><div><label for="discipline-filter">Record type</label><select id="discipline-filter"><option value="">All types</option><option>Write-up</option><option>Warning</option><option>Strike</option></select></div></div></div>';
 const list=data.length?'<div class="stack" id="discipline-list">'+data.map(x=>'<article class="record" data-discipline-kind="'+esc(x.kind)+'"><div class="recordhead"><div><div class="eyebrow">DISC-'+esc(x.id)+'</div><h3>'+esc(x.kind)+(personal?'':' · '+esc(x.member_name||x.member_fivem))+'</h3><small>'+esc(x.member_rank)+' · '+esc(x.callsign)+'</small></div><span class="tag '+(x.kind==='Strike'?'bad':x.kind==='Warning'?'warn':'')+'">'+esc(x.kind)+'</span></div><p><strong>Reason</strong></p><div class="pre">'+esc(x.reason)+'</div>'+(x.policy?'<p><strong>Policy:</strong> '+esc(x.policy)+'</p>':'')+(x.corrective?'<p><strong>Corrective action</strong></p><div class="pre">'+esc(x.corrective)+'</div>':'')+'<p class="muted">Issued by '+esc(x.issuer_name||x.issuer_fivem)+' · '+esc(datefmt(x.issued*1000))+'</p><p><strong>Automatically purges:</strong> '+esc(datefmt(x.expires*1000))+'</p></article>').join('')+'</div>':empty('No active disciplinary records.');
 return heading(personal?'My Files':'Disciplinary Management',personal?'Your private personnel disciplinary records.':'Create and review account-linked disciplinary records within your command authority.',controls)+'<div class="grid">'+counts.map(([label,value])=>'<div class="card stat"><div class="muted">'+label+'</div><strong>'+value+'</strong></div>').join('')+'</div>'+status+'<div class="card"><p>Records are retained for 90 days from issuance, then automatically removed. Write-ups and warnings do not block promotions; active strikes do.</p></div>'+filters+list;
}
function filterDiscipline(){
 const q=($('#discipline-search')?.value||'').toLowerCase();
 const kind=$('#discipline-filter')?.value||'';
 document.querySelectorAll('#discipline-list [data-discipline-kind]').forEach(x=>{x.hidden=!!((kind&&x.dataset.disciplineKind!==kind)||!x.textContent.toLowerCase().includes(q));});
}
document.addEventListener('input',e=>{if(e.target.id==='discipline-search')filterDiscipline()});
document.addEventListener('change',e=>{if(e.target.id==='discipline-filter')filterDiscipline()});
'''
p.write_text(s)
p=Path('static/style.css')
p.write_text(p.read_text()+'\n#discipline-list [hidden]{display:none!important}\n')


# Commander+ removal uses the same authority and rank checks as other command tools.
p=Path('app.py');s=p.read_text()
s=replace(s,"        if a=='discipline-create':",'''        if a=='discipline-remove':
            require(audit_purge.allowed(dict(u),ROLE_LEVELS),'Police Commander+ required.',403)
            record=one(c,'SELECT id,user_id,kind FROM discipline WHERE id=? AND expires>?',(integer(d,'id'),int(time.time())))
            require(record is not None,'Disciplinary record not found or already expired.',404)
            t=target(c,record['user_id'])
            require(t['id']!=u['id'] and can_manage(u,t),'Member is outside your disciplinary authority.',403)
            reason=val(d,'reason',1000)
            require(d.get('confirm')=='yes','Confirm removal of this disciplinary record.',400)
            c.execute('DELETE FROM discipline WHERE id=?',(record['id'],))
            audit(c,u,'Disciplinary record removed',f"DISC-{record['id']} | {record['kind']} | member {t['id']} ({t['username']}) | Reason: {reason}")
            return
        if a=='discipline-create':''')
s=replace(s,"        out['my_discipline']=discipline_records(c,u['id'])","        out['discipline_remove_allowed']=audit_purge.allowed(dict(u),ROLE_LEVELS)\n        out['my_discipline']=discipline_records(c,u['id'])")
p.write_text(s)
p=Path('static/app.js');s=p.read_text()
s=replace(s,"case 'discipline-new':{",'''case 'discipline-remove-open':{
 if(!S.discipline_remove_allowed)return;
 const record=(S.discipline||[]).find(x=>String(x.id)===String(id));
 if(!record)return;
 modal('Remove disciplinary record','discipline-remove','<p class="notice">Remove DISC-'+esc(record.id)+' · '+esc(record.kind)+' for '+esc(record.member_name||record.member_fivem)+'. This removes the record from the member’s files and leaves a command audit entry.</p>'+area('reason','Reason for removal','','required maxlength="1000"')+'<label><input type="checkbox" name="confirm" value="yes" required> I authorize removal of this disciplinary record.</label>',record.id,'Remove record','If this is the final active strike, the strike-based promotion restriction will be lifted. Other requirements remain in effect.');return;
}
case 'discipline-new':{''')
s=replace(s,"+esc(datefmt(x.expires*1000))+'</p></article>'","+esc(datefmt(x.expires*1000))+'</p>'+(!personal&&S.discipline_remove_allowed?'<div class=\"actions\">'+btn('Remove record','discipline-remove-open',x.id,'danger')+'</div>':'')+'</article>'")
p.write_text(s)
