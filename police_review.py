"""Review workflow for account-linked fictional police reports."""
import json
import police_reports as pr

def allowed(u,levels):
    return pr.allowed(u,levels) and pr.supervisor_allowed(u,levels)

def migrate(c):
    cols={r['name'] for r in c.execute('PRAGMA table_info(police_reports)')}
    for name,definition in [('review_status',"TEXT NOT NULL DEFAULT 'Pending Review'"),('review_version','INTEGER NOT NULL DEFAULT 0')]:
        if name not in cols: c.execute('ALTER TABLE police_reports ADD COLUMN '+name+' '+definition)
    c.execute("""CREATE TABLE IF NOT EXISTS police_report_reviews(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        report_id INTEGER NOT NULL REFERENCES police_reports(id),
        version INTEGER NOT NULL,
        action TEXT NOT NULL,
        actor_id INTEGER NOT NULL REFERENCES users(id),
        actor_name TEXT NOT NULL,
        note TEXT NOT NULL,
        corrections TEXT NOT NULL,
        snapshot TEXT NOT NULL,
        created TEXT NOT NULL,
        UNIQUE(report_id,version)
    )""")
    c.execute('CREATE INDEX IF NOT EXISTS police_report_review_queue ON police_reports(review_status,id)')

def queue(c,rows,u=None,levels=None):
    records=rows(c,'SELECT id,kind,author_id,author_name,author_rank,author_callsign,created,review_status,review_version FROM police_reports ORDER BY id DESC')
    return [r for r in records if r['kind']!='shift' or (u is not None and pr.auto_approval_allowed(u,levels))]

def identity(u):
    return (u.get('display_name') or u['fivem'])+' / '+u['rank']+' / '+u['callsign']

def history(c,rid,rows):
    result=rows(c,'SELECT version,action,actor_name,note,corrections,created FROM police_report_reviews WHERE report_id=? ORDER BY version DESC',(rid,))
    for r in result: r['corrections']=json.loads(r['corrections'])
    return result

def read(c,u,d,levels,require,one,rows,integer):
    pr.require_access(u,levels,require)
    r=one(c,'SELECT * FROM police_reports WHERE id=?',(integer(d,'id'),))
    require(r and (r['author_id']==u['id'] or allowed(u,levels) or u['level']>=6),'Report not found or access restricted.',404)
    require(r['kind']!='supervisor' or pr.supervisor_allowed(u,levels),'Report not found or access restricted.',404)
    require(r['kind']!='shift' or r['author_id']==u['id'] or pr.auto_approval_allowed(u,levels),'Shift report not found or access restricted.',404)
    r['fields']=json.loads(r['fields'])
    r['review_history']=history(c,r['id'],rows)
    return r

def save_event(c,r,u,action,note,corrections,now):
    c.execute('INSERT INTO police_report_reviews(report_id,version,action,actor_id,actor_name,note,corrections,snapshot,created) VALUES(?,?,?,?,?,?,?,?,?)',
        (r['id'],r['review_version']+1,action,u['id'],identity(u),note,json.dumps(corrections,ensure_ascii=False),r['fields'],now()))

def checked_report(c,d,one,integer,require):
    r=one(c,'SELECT * FROM police_reports WHERE id=?',(integer(d,'id'),))
    require(r,'Report not found.',404)
    return r

def text_value(d,key,limit,require):
    v=d.get(key,'')
    require(isinstance(v,str) and len(v)<=limit,'Invalid or excessive correction notes.',400)
    return v.strip()

def review(c,u,d,levels,require,one,integer,audit,now,send):
    require(allowed(u,levels),'Lieutenant or higher is required to review reports.')
    r=checked_report(c,d,one,integer,require)
    if r['kind']=='shift':require(pr.auto_approval_allowed(u,levels),'Captain or higher is required to review shift reports.',403)
    require(r['author_id']!=u['id'],'Another Captain+ must review your own shift report.' if r['kind']=='shift' else 'Another LT+ must review your own report.',403)
    require(r['review_status']=='Pending Review' and str(r['review_version'])==str(d.get('version')),'Report changed; reopen it before reviewing.',409)
    decision=d.get('decision')
    require(decision in ('approve','return'),'Select a review decision.',400)
    fields={f[0]:f[1] for _,fs in pr.TEMPLATES[r['kind']][1] for f in fs if len(f)<3 or f[2] not in ('sign','sign-rank','sign-name')}
    note=text_value(d,'review_note',3000,require)
    corrections={}
    for key in d:
        if key.startswith('fix_'):
            fid=key[4:]
            require(fid in fields,'Invalid correction field.',400)
            v=text_value(d,key,1000,require)
            if v: corrections[fid]={'label':fields[fid],'note':v}
    if decision=='return':
        require(note or corrections,'Specify what must be corrected before returning this report.',400)
        status='Corrections Required'; action='Returned for Correction'
    else:
        require(not corrections,'Clear field correction notes before approving.',400)
        if r['kind']=='shift':require(d.get('supervisor_certify')=='yes','Captain+ electronic signature is required before approval.',400)
        status='Approved'; action='Approved'
    save_event(c,r,u,action,note,corrections,now)
    c.execute('UPDATE police_reports SET review_status=?,review_version=review_version+1 WHERE id=?',(status,r['id']))
    number='RP-'+str(r['id'])
    send(c,u['id'],r['author_id'],identity(u),number+' — '+status,'Open MDPD - Police > Reports and select '+number+' to see the review decision and any correction notes.', 'Direct')
    audit(c,u,'Police report '+action.lower(),number)
    return {'report_number':number}

def resubmit(c,u,d,levels,require,one,integer,audit,now):
    pr.require_access(u,levels,require)
    r=checked_report(c,d,one,integer,require)
    if r['kind']=='shift':
        require(r['author_id']==u['id'],'Only the signing officer may correct a returned shift report.',403)
        require(r['review_status']=='Corrections Required','Only returned shift reports may be edited.',409)
        require(d.get('shift_certify')=='yes','Confirm your electronic officer signature.',400)
    else:require(u['level']>=5 and levels.get(u['rank'],-1)>=5,'Captain or higher is required to edit reports.',403)
    require(r['review_status'] in ('Corrections Required','Approved','Pending Review') and str(r['review_version'])==str(d.get('version')),'Report changed or is not awaiting corrections.',409)
    if r['kind']=='supervisor':require(pr.supervisor_allowed(u,levels),'Lieutenant or higher is required.',403)
    values=pr.validate(r['kind'],d,u,require)
    original=json.loads(r['fields'])
    for _,fs in pr.TEMPLATES[r['kind']][1]:
        for f in fs:
            if len(f)>2 and f[2] in ('sign','sign-rank','sign-name'):values[f[0]]=original.get(f[0],'')
    require(any(v!=json.loads(r['fields']).get(k) for k,v in values.items() if not any(f[0]==k and len(f)>2 and f[2] in ('sign','sign-rank','sign-name') for _,fs in pr.TEMPLATES[r['kind']][1] for f in fs)),'Make a correction before resubmitting.',400)
    note=text_value(d,'revision_note',2000,require)
    save_event(c,r,u,'Resubmitted',note,{},now)
    c.execute("UPDATE police_reports SET fields=?,review_status='Pending Review',review_version=review_version+1 WHERE id=?",(json.dumps(values,ensure_ascii=False),r['id']))
    number='RP-'+str(r['id'])
    audit(c,u,'Police report resubmitted',number)
    return {'report_number':number}
