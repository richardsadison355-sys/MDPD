"""Department-owned Google documents for fictional MDPD training."""
import os,json,time,secrets,hashlib,base64,re
from urllib.request import Request,urlopen
from urllib.parse import urlencode,parse_qs,urlparse,quote
from urllib.error import HTTPError,URLError
from cryptography.fernet import Fernet
import coursework,discord_auth
from division_center import command_clearance,access,approved_divisions

OWNER='adisonrichards5@gmail.com'
REDIRECT='https://mdpd-production.up.railway.app/api/google/callback'
DRIVE='https://www.googleapis.com/drive/v3'
DOCS='https://docs.googleapis.com/v1'
KIND='Managed Google Docs'
TITLE='Divisional SOP Review & Training Assessment'
INSTRUCTIONS="""Miami-Dade Police Department | Atlantic Coast RP
Office of Command Staff — K9 and SWAT training update

Review your own division's SOP. Complete all five sections in your individual Google document using original work, professional language and at least five complete sentences per section.

1. Divisional responsibilities (20 points): Explain the purpose, membership requirements, responsibilities, certifications and chain of command.
2. Standard operating procedures (25 points): Identify five important divisional policies, explain each in your own words and describe why compliance matters.
3. Professional judgment (20 points): Explain how you would handle unauthorized divisional activity, conflicting supervisory instructions, incomplete training records and community roleplay rule violations.
4. Documentation and accountability (20 points): Explain reporting, supervisory review, training documentation and accurate personnel records.
5. Personal development (15 points): Identify three improvement areas and explain your plan.

Due December 26, 2026 at 11:59 PM Eastern. Submit once. Your department-owned document becomes read-only to you; Command Staff can review and grade it. Do not include real-world personal or sensitive information."""
class GoogleError(Exception):pass
def ready():return bool(os.getenv('GOOGLE_CLIENT_ID') and os.getenv('GOOGLE_CLIENT_SECRET'))
def cipher():
    return Fernet(base64.urlsafe_b64encode(hashlib.sha256(('mdpd-google-v1:'+os.environ['GOOGLE_CLIENT_SECRET']).encode()).digest()))
def seal(v):return cipher().encrypt(v.encode()).decode()
def unseal(v):return cipher().decrypt(v.encode()).decode()
def request(url,method='GET',token=None,data=None,form=False,raw=False):
    headers={'Accept':'application/json'}
    if token:headers['Authorization']='Bearer '+token
    body=None
    if data is not None:
        headers['Content-Type']='application/x-www-form-urlencoded' if form else 'application/json'
        body=(urlencode(data) if form else json.dumps(data)).encode()
    try:
        with urlopen(Request(url,data=body,headers=headers,method=method),timeout=15) as r:
            result=r.read(2_000_001)
            if len(result)>2_000_000:raise GoogleError('Google response exceeds allowed size.')
            return result.decode('utf-8') if raw else json.loads(result or b'{}')
    except (HTTPError,URLError,TimeoutError,ValueError) as e:
        raise GoogleError('Google authorization or Drive request failed. Reconnect Google or try again.') from None
def token_request(data):
    return request('https://oauth2.googleapis.com/token','POST',data={**data,'client_id':os.environ['GOOGLE_CLIENT_ID'],'client_secret':os.environ['GOOGLE_CLIENT_SECRET']},form=True)
def refresh(stored):
    if not stored:raise GoogleError('Connect Google first.')
    try:return token_request({'grant_type':'refresh_token','refresh_token':unseal(stored)})['access_token']
    except Exception:raise GoogleError('Google authorization expired. Reconnect the account.') from None
def migrate(c):
    c.execute('CREATE TABLE IF NOT EXISTS google_course_links(user_id INTEGER PRIMARY KEY REFERENCES users(id),sub TEXT UNIQUE NOT NULL,email TEXT UNIQUE NOT NULL,refresh TEXT NOT NULL DEFAULT "")')
    c.execute('CREATE TABLE IF NOT EXISTS google_course_owner(id INTEGER PRIMARY KEY CHECK(id=1),email TEXT NOT NULL,refresh TEXT NOT NULL)')
    c.execute('CREATE TABLE IF NOT EXISTS google_course_oauth(state TEXT PRIMARY KEY,user_id INTEGER NOT NULL,session TEXT NOT NULL,mode TEXT NOT NULL,expires INTEGER NOT NULL,verifier TEXT NOT NULL)')
    c.execute('CREATE TABLE IF NOT EXISTS google_course_docs(item_id INTEGER NOT NULL,user_id INTEGER NOT NULL,file_id TEXT NOT NULL UNIQUE,permission_id TEXT NOT NULL,email TEXT NOT NULL,locked INTEGER NOT NULL DEFAULT 0,PRIMARY KEY(item_id,user_id))')
    c.execute('CREATE TABLE IF NOT EXISTS google_course_reviewers(file_id TEXT NOT NULL,user_id INTEGER NOT NULL,permission_id TEXT NOT NULL,PRIMARY KEY(file_id,user_id))')
    c.execute('CREATE TABLE IF NOT EXISTS google_course_seed(id INTEGER PRIMARY KEY CHECK(id=1),item_id INTEGER NOT NULL)')
def seed_existing(c,now):
    cols={r[1] for r in c.execute('PRAGMA table_info(users)')}
    if not {'id','active','deleted','level','rank'}.issubset(cols):return
    row=c.execute("SELECT id FROM users WHERE active=1 AND deleted=0 AND level>=5 AND rank IN ('Captain','Police Commander','Commander','Deputy Chief','Assistant Chief','Assistant Chief of Police','Chief','Chief of Police') ORDER BY level DESC,id LIMIT 1").fetchone()
    if row:seed(c,{'id':row[0]},now)
def seed(c,u,now):
    if c.execute('SELECT 1 FROM google_course_seed WHERE id=1').fetchone():return
    c.execute('INSERT OR IGNORE INTO google_course_seed SELECT 1,id FROM course_items WHERE kind=? AND title=? LIMIT 1',(KIND,TITLE))
    if c.execute('SELECT 1 FROM google_course_seed WHERE id=1').fetchone():return
    m=c.execute("SELECT id FROM course_modules WHERE lower(trim(title))='update' ORDER BY id LIMIT 1").fetchone()
    mid=m[0] if m else c.execute('INSERT INTO course_modules(title,description,author_id,created) VALUES(?,?,?,?)',('Update','Divisional SOP training updates.',u['id'],now())).lastrowid
    i=c.execute('INSERT INTO course_items(module_id,title,instructions,kind,due,points,author_id,created,published,audience) VALUES(?,?,?,?,?,?,?,?,1,?)',(mid,TITLE,INSTRUCTIONS,KIND,'2026-12-27T04:59:00+00:00',100,u['id'],now(),'k9,swat')).lastrowid
    c.execute('INSERT INTO google_course_seed VALUES(1,?)',(i,))
def admin(u,levels):return command_clearance(u,levels)
def digest(s):return hashlib.sha256(s.encode()).hexdigest()
def redirect(h,status):return discord_auth.redirect(h,'/?google_status='+status)
def start(h,c,u,s,levels,mode):
    if not ready() or not coursework.active(u) or not s:return redirect(h,'unavailable')
    if mode=='owner' and not admin(u,levels):return redirect(h,'denied')
    if mode not in ('owner','link','import'):return redirect(h,'denied')
    state=secrets.token_urlsafe(32);verifier=secrets.token_urlsafe(64)
    c.execute('DELETE FROM google_course_oauth WHERE expires<?',(int(time.time()),))
    c.execute('INSERT INTO google_course_oauth VALUES(?,?,?,?,?,?)',(digest(state),u['id'],s['token'],mode,int(time.time())+600,verifier));c.commit()
    scope='openid email'
    if mode=='owner':scope+=' https://www.googleapis.com/auth/drive.file'
    if mode=='import':scope+=' https://www.googleapis.com/auth/drive.readonly'
    q={'client_id':os.environ['GOOGLE_CLIENT_ID'],'redirect_uri':REDIRECT,'response_type':'code','scope':scope,'state':state,'code_challenge':base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip('='),'code_challenge_method':'S256','access_type':'offline','prompt':'consent select_account'}
    if mode=='owner':q['login_hint']=OWNER
    return discord_auth.redirect(h,'https://accounts.google.com/o/oauth2/v2/auth?'+urlencode(q))
def callback(h,c,u,s,levels,one,audit):
    if not coursework.active(u) or not s:return redirect(h,'denied')
    q=parse_qs(urlparse(h.path).query);st=q.get('state',[''])[0];code=q.get('code',[''])[0]
    if not st or not code or len(st)>200 or len(code)>2048:return redirect(h,'cancelled')
    c.execute('BEGIN IMMEDIATE')
    flow=one(c,'SELECT * FROM google_course_oauth WHERE state=? AND user_id=? AND session=? AND expires>?',(digest(st),u['id'],s['token'],int(time.time())))
    if flow:c.execute('DELETE FROM google_course_oauth WHERE state=?',(digest(st),))
    c.commit()
    if not flow:return redirect(h,'expired')
    try:
        t=token_request({'grant_type':'authorization_code','code':code,'redirect_uri':REDIRECT,'code_verifier':flow['verifier']})
        me=request('https://openidconnect.googleapis.com/v1/userinfo',token=t['access_token'])
        email=me.get('email','').lower();sub=me.get('sub','')
        if me.get('email_verified') is not True or not email or not sub:return redirect(h,'denied')
        c.execute('BEGIN IMMEDIATE')
        if flow['mode']=='owner':
            if not admin(u,levels) or email!=OWNER or not t.get('refresh_token'):raise GoogleError('Owner authorization denied.')
            c.execute('INSERT OR REPLACE INTO google_course_owner VALUES(1,?,?)',(email,seal(t['refresh_token'])))
            existing=one(c,'SELECT * FROM google_course_links WHERE user_id=?',(u['id'],))
            if not existing and not one(c,'SELECT user_id FROM google_course_links WHERE sub=? OR email=?',(sub,email)):
                c.execute('INSERT INTO google_course_links(user_id,sub,email) VALUES(?,?,?)',(u['id'],sub,email))
        else:
            existing=one(c,'SELECT * FROM google_course_links WHERE user_id=?',(u['id'],))
            if existing and (existing['sub']!=sub or existing['email']!=email):raise GoogleError('Account already linked.')
            if email==OWNER and not admin(u,levels):raise GoogleError('Department account reserved.')
            if one(c,'SELECT user_id FROM google_course_links WHERE (sub=? OR email=?) AND user_id!=?',(sub,email,u['id'])):raise GoogleError('Google account already linked.')
            stored=existing['refresh'] if existing else ''
            if flow['mode']=='import':
                if not t.get('refresh_token'):raise GoogleError('Drive permission not granted.')
                stored=seal(t['refresh_token'])
            c.execute('INSERT OR REPLACE INTO google_course_links VALUES(?,?,?,?)',(u['id'],sub,email,stored))
        audit(c,u,'Google account authorized',flow['mode']);c.commit()
        return redirect(h,'connected')
    except Exception:
        c.rollback();return redirect(h,'failed')
def state(c,u,levels,one,rows):
    if not coursework.active(u):return {}
    link=one(c,'SELECT email,refresh FROM google_course_links WHERE user_id=?',(u['id'],))
    return {'configured':ready(),'owner_ready':bool(one(c,'SELECT id FROM google_course_owner WHERE id=1')),'admin':admin(u,levels),'email':link['email'] if link else '', 'import_ready':bool(link and link['refresh']),'docs':rows(c,'SELECT item_id,file_id,locked FROM google_course_docs WHERE user_id=?',(u['id'],))}
def owner_token(c,one):
    owner=one(c,'SELECT * FROM google_course_owner WHERE id=1 AND email=?',(OWNER,))
    if not owner:raise GoogleError('An authorized Captain+ must connect the department Google account first.')
    return refresh(owner['refresh'])
def file_url(fid):return 'https://docs.google.com/document/d/'+fid+'/edit'
def perm(token,fid,role,email):
    return request(DRIVE+'/files/'+quote(fid,safe='')+'/permissions?sendNotificationEmail=false&fields=id,role','POST',token,{'type':'user','role':role,'emailAddress':email})
def student(c,u,item,levels,require):
    # Command can preview any assignment but may only submit as an actual approved member.
    audience=item.get('audience','')
    if audience:
        allowed=approved_divisions(c,u) if command_clearance(u,levels) else access(c,u,levels,fresh=True)[0]
        require(bool(set(audience.split(','))&set(allowed)),'Assignment is restricted to approved divisions.',403)
def mutate(action,c,u,d,levels,require,one,rows,integer,audit,now):
    require(coursework.active(u),'Active personnel required.',403)
    require(ready(),'Google credentials unavailable.',503)
    try:
        link=one(c,'SELECT * FROM google_course_links WHERE user_id=?',(u['id'],))
        require(link,'Link your Google account first.',403)
        if action=='course-google-review':
            require(command_clearance(u,levels),'Captain+ only.',403)
            r=one(c,'SELECT g.* FROM google_course_docs g JOIN course_submissions s ON s.item_id=g.item_id AND s.user_id=g.user_id WHERE s.id=? AND g.locked=1',(integer(d,'id'),))
            require(r,'Submitted document unavailable.',404)
            require(r['user_id']!=u['id'],'Cannot grant yourself editing access to your own submission.',403)
            if link['email']!=OWNER:
                token=owner_token(c,one)
                p=perm(token,r['file_id'],'writer',link['email'])
                c.execute('INSERT OR REPLACE INTO google_course_reviewers VALUES(?,?,?)',(r['file_id'],u['id'],p['id']))
            audit(c,u,'Google coursework reviewer access','Document review')
            return {'url':file_url(r['file_id'])}
        item=coursework.item_for(c,d,require,one,integer)
        require(item['kind']==KIND and item['published'],'Assignment unavailable.',404)
        student(c,u,item,levels,require)
        from datetime import datetime,timezone
        current=datetime.now(timezone.utc)
        require(not item['available_from'] or current>=datetime.fromisoformat(item['available_from']),'Assignment not open.',409)
        require(not item['available_until'] or current<=datetime.fromisoformat(item['available_until']),'Assignment closed.',409)
        coursework.unsubmitted(c,u,item,require)
        require(link['email']!=OWNER,'Use a separate personal Google account for submission.',403)
        if action=='course-google-list':
            token=refresh(link['refresh'])
            result=request(DRIVE+'/files?'+urlencode({'q':"trashed = false and mimeType = 'application/vnd.google-apps.document'",'fields':'nextPageToken,files(id,name)','pageSize':100,'orderBy':'modifiedTime desc'}),token=token)
            return {'files':result.get('files',[])}
        doc=one(c,'SELECT * FROM google_course_docs WHERE item_id=? AND user_id=?',(item['id'],u['id']))
        token=owner_token(c,one)
        if action=='course-google-create':
            if doc:return {'url':file_url(doc['file_id'])}
            source=d.get('source','');imported=''
            if source:
                require(isinstance(source,str) and re.fullmatch('[A-Za-z0-9_-]{1,200}',source),'Invalid Drive file.',400)
                imported=request(DRIVE+'/files/'+source+'/export?mimeType=text%2Fplain',token=refresh(link['refresh']),raw=True)
                require(len(imported)<=40000,'Imported document too large.',400)
            title=item['title']+' — '+coursework.identity(u)
            f=request(DRIVE+'/files?fields=id','POST',token,{'name':title,'mimeType':'application/vnd.google-apps.document','writersCanShare':False})
            fid=f['id']
            try:
                contents=title+'\n\n'+item['instructions']+'\n\nYOUR RESPONSES\n\n'+(imported or '1. Divisional responsibilities\n\n\n2. Standard operating procedures\n\n\n3. Professional judgment\n\n\n4. Documentation and accountability\n\n\n5. Personal development\n\n')
                request(DOCS+'/documents/'+fid+':batchUpdate','POST',token,{'requests':[{'insertText':{'location':{'index':1},'text':contents}}]})
                p=perm(token,fid,'writer',link['email'])
                c.execute('INSERT INTO google_course_docs(item_id,user_id,file_id,permission_id,email) VALUES(?,?,?,?,?)',(item['id'],u['id'],fid,p['id'],link['email']))
            except Exception:
                try:request(DRIVE+'/files/'+fid,'DELETE',token)
                except GoogleError:pass
                raise
            audit(c,u,'Managed Google document created',str(item['id']))
            return {'url':file_url(fid)}
        if action=='course-google-submit':
            require(doc and doc['email']==link['email'],'Create your individual document first.',400)
            require(d.get('certify')=='yes','Confirm submission.',400)
            require(not doc['locked'],'Already locked.',409)
            # Remove writer access before recording success; no arbitrary links accepted.
            result=request(DRIVE+'/files/'+doc['file_id']+'/permissions/'+doc['permission_id']+'?fields=id,role','PATCH',token,{'role':'reader'})
            require(result.get('role')=='reader','Google did not confirm the document lock.',502)
            c.execute('UPDATE google_course_docs SET locked=1 WHERE item_id=? AND user_id=?',(item['id'],u['id']))
            return coursework.insert_submission(c,u,item,file_url(doc['file_id']),'',None,None,now,audit)
        require(False,'Unknown Google action.',400)
    except GoogleError as e:require(False,str(e),502)
