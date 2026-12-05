"""ACRP departmental coursework: private submissions and forward-only quizzes."""
import base64,binascii,json,re
from datetime import datetime,timezone
from urllib.parse import urlsplit
from division_center import command_clearance

KINDS=('Text entry','File upload','Website link','Google Docs link','Quiz')
MAX_FILE=2*1024*1024
EXTENSIONS={'pdf','docx','doc','txt','rtf','png','jpg','jpeg','xlsx','csv','pptx'}
def migrate(c):
    c.execute("""CREATE TABLE IF NOT EXISTS course_modules(id INTEGER PRIMARY KEY AUTOINCREMENT,title TEXT NOT NULL,description TEXT NOT NULL,author_id INTEGER NOT NULL REFERENCES users(id),created TEXT NOT NULL)""")
    c.execute("""CREATE TABLE IF NOT EXISTS course_items(id INTEGER PRIMARY KEY AUTOINCREMENT,module_id INTEGER NOT NULL REFERENCES course_modules(id),title TEXT NOT NULL,instructions TEXT NOT NULL,kind TEXT NOT NULL,due TEXT NOT NULL,points INTEGER NOT NULL,questions TEXT NOT NULL DEFAULT '[]',author_id INTEGER NOT NULL REFERENCES users(id),created TEXT NOT NULL)""")
    c.execute("""CREATE TABLE IF NOT EXISTS course_submissions(id INTEGER PRIMARY KEY AUTOINCREMENT,item_id INTEGER NOT NULL REFERENCES course_items(id),user_id INTEGER NOT NULL REFERENCES users(id),author_name TEXT NOT NULL,content TEXT NOT NULL DEFAULT '',filename TEXT NOT NULL DEFAULT '',file_data BLOB,created TEXT NOT NULL,late INTEGER NOT NULL DEFAULT 0,score INTEGER,feedback TEXT NOT NULL DEFAULT '',reviewer TEXT NOT NULL DEFAULT '',graded TEXT NOT NULL DEFAULT '',UNIQUE(item_id,user_id))""")
    c.execute("""CREATE TABLE IF NOT EXISTS course_attempts(item_id INTEGER NOT NULL REFERENCES course_items(id),user_id INTEGER NOT NULL REFERENCES users(id),position INTEGER NOT NULL DEFAULT 0,answers TEXT NOT NULL DEFAULT '[]',PRIMARY KEY(item_id,user_id))""")
    cols={r[1] for r in c.execute('PRAGMA table_info(course_items)')}
    if 'published' not in cols:
        c.execute('ALTER TABLE course_items ADD COLUMN published INTEGER NOT NULL DEFAULT 1')
    if 'available_from' not in cols:
        c.execute("ALTER TABLE course_items ADD COLUMN available_from TEXT NOT NULL DEFAULT ''")
    if 'available_until' not in cols:
        c.execute("ALTER TABLE course_items ADD COLUMN available_until TEXT NOT NULL DEFAULT ''")
def active(u):
    return bool(u and u.get('active',1) and not u.get('must_change') and not u.get('must_complete_profile'))
def identity(u):
    return (u.get('display_name') or u['fivem'])+' / '+u['rank']+' / '+u['callsign']
def text(d,k,maxlen,require,optional=False):
    v=d.get(k,'')
    require(isinstance(v,str) and len(v)<=maxlen and (optional or bool(v.strip())),'Invalid or missing '+k.replace('_',' ')+'.',400)
    return v.strip()
def due_date(v,require):
    try:
        dt=datetime.fromisoformat(v.replace('Z','+00:00'))
        if dt.tzinfo is None:raise ValueError()
        return dt.astimezone(timezone.utc).isoformat()
    except (ValueError,AttributeError):require(False,'Choose a due date and time with timezone.',400)
def is_late(item):
    return int(datetime.now(timezone.utc)>datetime.fromisoformat(item['due']))
def parse_link(v,kind,require):
    try:
        p=urlsplit(v)
        require(p.scheme=='https' and bool(p.hostname) and not p.username and not p.password and not any(ord(x)<33 for x in v),'Use a valid HTTPS link.',400)
        if kind=='Google Docs link':
            require(p.hostname=='docs.google.com' and re.match(r'^/document/(?:u/[0-9]+/)?d/[A-Za-z0-9_-]+(?:/|$)',p.path),'Enter a Google Docs document sharing link.',400)
    except ValueError:require(False,'Invalid link.',400)
    return v
def state(c,u,levels,rows):
    if not active(u):return {'eligible':False,'command':False,'modules':[],'items':[],'mine':[],'queue':[],'attempts':[]}
    cmd=command_clearance(u,levels)
    modules=rows(c,'SELECT * FROM course_modules ORDER BY id' if cmd else 'SELECT * FROM course_modules WHERE id IN (SELECT module_id FROM course_items WHERE published=1) ORDER BY id')
    items=rows(c,'SELECT * FROM course_items ORDER BY id' if cmd else 'SELECT * FROM course_items WHERE published=1 ORDER BY id')
    for item in items:
        q=json.loads(item.pop('questions'));item['count']=len(q)
    sql='SELECT id,item_id,user_id,author_name,content,filename,created,late,score,feedback,reviewer,graded FROM course_submissions'
    mine=rows(c,sql+' WHERE user_id=?'+('' if cmd else ' AND item_id IN (SELECT id FROM course_items WHERE published=1)')+' ORDER BY id DESC',(u['id'],))
    queue=rows(c,sql+' ORDER BY id DESC') if cmd else []
    attempts=[r[0] for r in c.execute('SELECT item_id FROM course_attempts WHERE user_id=?'+('' if cmd else ' AND item_id IN (SELECT id FROM course_items WHERE published=1)'),(u['id'],))]
    return {'eligible':True,'command':cmd,'modules':modules,'items':items,'mine':mine,'queue':queue,'attempts':attempts}
def item_for(c,d,require,one,integer):
    item=one(c,'SELECT * FROM course_items WHERE id=?',(integer(d,'item_id'),))
    require(item,'Assignment unavailable.',404);return item
def unsubmitted(c,u,item,require):
    require(not c.execute('SELECT 1 FROM course_submissions WHERE item_id=? AND user_id=?',(item['id'],u['id'])).fetchone(),'Already submitted.',409)
def insert_submission(c,u,item,content,filename,raw,score,now,audit):
    rid=c.execute('INSERT INTO course_submissions(item_id,user_id,author_name,content,filename,file_data,created,late,score) VALUES(?,?,?,?,?,?,?,?,?)',(item['id'],u['id'],identity(u),content,filename,raw,now(),is_late(item),score)).lastrowid
    audit(c,u,'Department coursework submitted','CW-'+str(rid))
    return {'complete':True,'number':'CW-'+str(rid),'score':score,'points':item['points']}
def quiz_page(item,attempt):
    qs=json.loads(item['questions']);pos=attempt['position']
    q=qs[pos]
    return {'item_id':item['id'],'title':item['title'],'position':pos,'total':len(qs),'question':[str(pos),q['prompt'],q['options']]}
def mutate(action,c,u,d,levels,require,one,rows,integer,audit,now):
    require(active(u),'Active personnel account required.',403)
    cmd=command_clearance(u,levels)
    if action=='course-state':return state(c,u,levels,rows)
    if action=='course-module-create':
        require(cmd,'Captain+ only.',403)
        title=text(d,'title',120,require);desc=text(d,'description',4000,require)
        rid=c.execute('INSERT INTO course_modules(title,description,author_id,created) VALUES(?,?,?,?)',(title,desc,u['id'],now())).lastrowid
        audit(c,u,'Course module published','Module '+str(rid));return {'id':rid}
    if action=='course-item-create':
        require(cmd,'Captain+ only.',403)
        mid=integer(d,'module_id');require(c.execute('SELECT 1 FROM course_modules WHERE id=?',(mid,)).fetchone(),'Select a module.',400)
        title=text(d,'title',120,require);instructions=text(d,'instructions',10000,require)
        kind=d.get('kind');require(kind in KINDS,'Invalid submission type.',400)
        due=due_date(text(d,'due',50,require),require)
        available_from=due_date(d['available_from'],require) if d.get('available_from') else ''
        available_until=due_date(d['available_until'],require) if d.get('available_until') else ''
        require(not available_from or available_from<=due,'Available from cannot be after due date.',400)
        require(not available_until or available_until>=due,'Available until cannot be before due date.',400)
        require(d.get('publication','draft') in ('draft','publish'),'Invalid publication status.',400)
        published=int(d.get('publication')=='publish')
        points=integer(d,'points');require(1<=points<=1000,'Points must be 1–1000.',400)
        qs=[]
        if kind=='Quiz':
            source=d.get('questions')
            require(isinstance(source,list) and 1<=len(source)<=50,'Add 1–50 quiz questions.',400)
            for q in source:
                require(isinstance(q,dict),'Invalid question.',400)
                prompt=text(q,'prompt',1000,require);opts=q.get('options')
                require(isinstance(opts,list) and len(opts)==4 and all(isinstance(v,str) and 0<len(v.strip())<=500 for v in opts),'Four answer choices required.',400)
                opts=[v.strip() for v in opts]
                require(len(set(v.casefold() for v in opts))==4,'Answer choices must be distinct.',400)
                correct=q.get('correct')
                require(type(correct) is int and 0<=correct<4,'Select the correct answer.',400)
                qs.append({'prompt':prompt,'options':opts,'correct':correct})
        rid=c.execute('INSERT INTO course_items(module_id,title,instructions,kind,due,points,questions,author_id,created,published,available_from,available_until) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)',(mid,title,instructions,kind,due,points,json.dumps(qs,ensure_ascii=False),u['id'],now(),published,available_from,available_until)).lastrowid
        audit(c,u,'Course assignment published' if published else 'Course assignment draft saved','Assignment '+str(rid));return {'id':rid}
    if action=='course-publication':
        require(cmd,'Captain+ only.',403)
        item=item_for(c,d,require,one,integer)
        decision=d.get('publication')
        require(decision in ('draft','publish'),'Invalid publication status.',400)
        # Existing work is never deleted; unpublishing pauses active attempts.
        c.execute('UPDATE course_items SET published=? WHERE id=?',(int(decision=='publish'),item['id']))
        audit(c,u,'Course assignment '+('published' if decision=='publish' else 'unpublished'),'Assignment '+str(item['id']))
        return {'id':item['id']}
    if action=='course-download':
        r=one(c,'SELECT s.user_id,s.filename,s.file_data,i.published FROM course_submissions s JOIN course_items i ON i.id=s.item_id WHERE s.id=?',(integer(d,'id'),))
        require(r and ((r['user_id']==u['id'] and r['published']) or cmd),'File unavailable.',404)
        require(r['file_data'] is not None,'No attached file.',404)
        return {'filename':r['filename'],'data':base64.b64encode(r['file_data']).decode('ascii')}
    if action=='course-grade':
        require(cmd,'Captain+ only.',403)
        r=one(c,'SELECT s.*,i.points,i.kind FROM course_submissions s JOIN course_items i ON i.id=s.item_id WHERE s.id=?',(integer(d,'id'),))
        require(r,'Submission unavailable.',404)
        require(r['user_id']!=u['id'],'Another command member must grade your own work.',403)
        require(r['kind']!='Quiz','Quiz scores are graded automatically.',400)
        score=integer(d,'score');require(0<=score<=r['points'],'Score exceeds available points.',400)
        feedback=text(d,'feedback',4000,require)
        c.execute('UPDATE course_submissions SET score=?,feedback=?,reviewer=?,graded=? WHERE id=?',(score,feedback,identity(u),now(),r['id']))
        audit(c,u,'Course assignment graded','CW-'+str(r['id']));return {'id':r['id']}
    item=item_for(c,d,require,one,integer)
    require(item['published'],'Assignment unavailable.',404)
    current=datetime.now(timezone.utc)
    require(not item['available_from'] or current>=datetime.fromisoformat(item['available_from']),'Assignment is not open yet.',409)
    require(not item['available_until'] or current<=datetime.fromisoformat(item['available_until']),'Assignment is closed.',409)
    unsubmitted(c,u,item,require)
    if action=='course-submit':
        require(item['kind']!='Quiz','Use the quiz workflow.',400)
        kind=item['kind'];content='';filename='';raw=None
        if kind=='File upload':
            filename=text(d,'filename',150,require)
            require(bool(re.fullmatch(r'[A-Za-z0-9 _().-]+',filename)) and filename.rsplit('.',1)[-1].lower() in EXTENSIONS,'Unsupported filename or file type.',400)
            encoded=d.get('file_data','')
            require(isinstance(encoded,str) and 0<len(encoded)<=2796204,'Choose a file under 2 MB.',400)
            try:raw=base64.b64decode(encoded,validate=True)
            except (ValueError,binascii.Error):require(False,'Invalid file.',400)
            require(0<len(raw)<=MAX_FILE,'Choose a file under 2 MB.',400)
        elif kind in ('Website link','Google Docs link'):
            content=parse_link(text(d,'content',2000,require),kind,require)
        else:content=text(d,'content',20000,require)
        require(d.get('certify')=='yes','Confirm your submission.',400)
        return insert_submission(c,u,item,content,filename,raw,None,now,audit)
    require(item['kind']=='Quiz','Not a quiz.',400)
    attempt=one(c,'SELECT * FROM course_attempts WHERE item_id=? AND user_id=?',(item['id'],u['id']))
    if action=='course-quiz-start':
        if not attempt:
            require(d.get('quiz_warning')=='yes','Acknowledge the quiz rules.',400)
            c.execute('INSERT INTO course_attempts(item_id,user_id) VALUES(?,?)',(item['id'],u['id']))
            attempt={'position':0}
        return quiz_page(item,attempt)
    if action=='course-quiz-answer':
        require(attempt,'Start the quiz first.',409)
        pos=attempt['position'];qs=json.loads(item['questions'])
        require(str(d.get('position'))==str(pos),'Question already answered. Resume quiz.',409)
        require(d.get('answer_confirm')=='yes','Confirm final answer.',400)
        choice=d.get('choice')
        require(isinstance(choice,str) and choice in ('0','1','2','3'),'Select an answer.',400)
        answers=json.loads(attempt['answers']);answers.append(int(choice))
        changed=c.execute('UPDATE course_attempts SET position=position+1,answers=? WHERE item_id=? AND user_id=? AND position=?',(json.dumps(answers),item['id'],u['id'],pos)).rowcount
        require(changed==1,'Question already answered.',409)
        if pos+1<len(qs):return quiz_page(item,{'position':pos+1})
        correct=sum(a==q['correct'] for a,q in zip(answers,qs))
        score=round(correct*item['points']/len(qs))
        result=insert_submission(c,u,item,json.dumps({'answers':answers,'correct':correct,'total':len(qs)}),'',None,score,now,audit)
        c.execute('DELETE FROM course_attempts WHERE item_id=? AND user_id=?',(item['id'],u['id']))
        return result
    require(False,'Unknown coursework action.',400)
