import re, base64
import fitz

def spans(page):
    return [s for b in page.get_text('dict')['blocks'] for l in b.get('lines',[]) for s in l['spans']]
def norm(s):
    return re.sub(r'[^a-z0-9]','',s.lower())
def center(s):return (s['bbox'][0]+s['bbox'][2])/2

def revised(raw):
    with fitz.open(stream=raw,filetype='pdf') as doc:
        wide=abs(doc[0].rect.width-1008)<1
        width=1008 if wide else 792
        assert 1<=len(doc)<=50 and all(abs(p.rect.width-width)<1 and abs(p.rect.height-612)<1 and p.rotation==0 for p in doc),'Unsupported roster layout'
        call_lo,call_hi=(140,180) if wide else (100,145)
        name_lo,name_hi=(35,135) if wide else (29,100)
        status_lo,status_hi=(658,713) if wide else (508,555)
        name_x,name_size=(38,9.5) if wide else (33,8)
        data=[spans(p) for p in doc]
        def find_call(call):
            matches=[(i,s) for i,ss in enumerate(data) for s in ss if s['text'].strip()==call and call_lo<center(s)<call_hi]
            assert len(matches)==1,'Callsign not unique'
            i,s=matches[0];y=s['origin'][1]
            row=[v for v in data[i] if abs(v['origin'][1]-y)<1.2]
            return i,y,row
        sn=[(i,s) for i,ss in enumerate(data) for s in ss if norm(s['text'])=='jsnugs' and name_lo<=s['origin'][0]<name_hi]
        assert len(sn)==1,'Snugs name not unique'
        si,ss=sn[0];sy=ss['origin'][1];sr=[v for v in data[si] if abs(v['origin'][1]-sy)<1.2]
        assert any(re.fullmatch(r'1L-?\d+',s['text'].strip()) and call_lo<center(s)<call_hi for s in sr),'Snugs callsign missing'
        def status(row):
            matches=[s for s in row if status_lo<center(s)<status_hi and norm(s['text']) in ('active','inactive','vacant')]
            assert len(matches)==1,'Status not unique'
            return matches[0]
        st=status(sr)
        assert norm(st['text']) in ('inactive','active'),'Snugs unexpected status'
        delta={'active':0,'inactive':0,'vacant':0}
        changes={}
        def plan(i,s,value,kind):changes.setdefault(i,[]).append((s,value,kind))
        for i,s,new in [(si,st,'ACTIVE')]:
            old=norm(s['text']);target=new.lower()
            if old!=target:delta[old]-=1;delta[target]+=1;plan(i,s,new,'status')
        if not changes:return raw,False
        pattern=re.compile(r'^(\d+) positions\s*/\s*(\d+) active\s*/\s*(\d+) vacant(?:\s*/\s*(\d+) inactive)?$',re.I)
        summaries=[]
        for i,ss in enumerate(data):
            labels=[(s,pattern.fullmatch(s['text'].strip())) for s in ss if s['origin'][1]<60]
            labels=[(s,m) for s,m in labels if m]
            assert len(labels)==1,'Roster summary format not recognized'
            s,m=labels[0];total,a,v,ina=(int(x or 0) for x in m.groups());assert total==a+v+ina,'Roster totals inconsistent'
            summaries.append((total,a,v,ina));a+=delta['active'];v+=delta['vacant'];ina+=delta['inactive'];assert min(a,v,ina)>=0 and total==a+v+ina,'Updated totals inconsistent'
            plan(i,s,f'{total} positions  /  {a} active  /  {v} vacant  /  {ina} inactive','summary')
        assert len(set(summaries))==1,'Roster summary differs between pages'
        for i,edits in changes.items():
            page=doc[i]
            for s,value,kind in edits:
                if kind!='name':page.add_redact_annot(fitz.Rect(s['bbox']),fill=False,cross_out=False)
            page.apply_redactions(images=0,graphics=0,text=0)
            for s,value,kind in edits:
                x,y=s['origin'];size=s['size']
                if kind=='status':
                    if wide:
                        assert 8<=size<=10,'Unexpected status font size'
                        baseline=sy
                        fill=(.063,.231,.169) if value=='ACTIVE' else (.55,.13,.16)
                        color=(1,1,1);size=8.2;y=baseline-.6
                        rect=fitz.Rect(status_lo,baseline-10.3,status_hi,baseline+2.7)
                    else:
                        assert abs(size-8)<.5,'Unexpected status font size'
                        fill=(.863,.933,.894) if value=='ACTIVE' else (.94,.88,.88)
                        color=(.129,.337,.231) if value=='ACTIVE' else (.55,.13,.16)
                        rect=fitz.Rect(status_lo,y-8.75,status_hi,y+4.75)
                    page.draw_rect(rect,color=None,fill=fill,overlay=True)
                    x=(status_lo+status_hi)/2-fitz.get_text_length(value,fontname='hebo',fontsize=size)/2
                    page.insert_text((x,y),value,fontname='hebo',fontsize=size,color=color)
                elif kind=='summary':
                    x=s['bbox'][2]-fitz.get_text_length(value,fontname='helv',fontsize=size)
                    assert x>400,'Summary would overlap title'
                    rgb=s['color'];color=tuple(((rgb>>shift)&255)/255 for shift in (16,8,0))
                    page.insert_text((x,y),value,fontname='helv',fontsize=size,color=color)
                else:page.insert_text((x,y),value,fontname='hebo' if wide else 'helv',fontsize=size,color=(.145,.165,.188))
        result=doc.tobytes(garbage=4,deflate=True)
    with fitz.open(stream=result,filetype='pdf') as check:
        for i,y,name,status in [(si,sy,'jsnugs','active')]:
            row=[norm(s['text']) for s in spans(check[i]) if abs(s['origin'][1]-y)<1.2]
            assert name in row and status in row,'Edited row verification failed'
    return result,True

def apply(c,now):
    key='roster_revision_20261209_snugs_active'
    if c.execute('SELECT 1 FROM settings WHERE key=?',(key,)).fetchone():return
    record=c.execute("SELECT value FROM settings WHERE key='roster_pdf'").fetchone()
    if not record:print('[MDPD] Roster revision skipped: no published roster',flush=True);return
    try:
        raw=base64.b64decode(record[0],validate=True)
        result,changed=revised(raw)
        assert len(result)<=2097152,'Updated PDF exceeds upload limit'
    except Exception as e:
        print('[MDPD] Roster revision skipped safely: '+(str(e) if isinstance(e,AssertionError) else type(e).__name__),flush=True);return
    if changed:
        c.execute("INSERT OR IGNORE INTO settings(key,value) VALUES('roster_revision_20261209_snugs_active_original_pdf',?)",(record[0],))
        c.execute("INSERT OR REPLACE INTO settings(key,value) VALUES('roster_pdf',?)",(base64.b64encode(result).decode('ascii'),))
        c.execute("INSERT OR REPLACE INTO settings(key,value) VALUES('roster_pdf_updated',?)",(now(),))
    c.execute('INSERT INTO settings(key,value) VALUES(?,?)',(key,now()))
    print('[MDPD] Roster revision '+('applied' if changed else 'already present')+': J. Snugs active',flush=True)


# One-time redesign of the published roster, retaining all personnel data.
from pathlib import Path
from collections import Counter
DPD_ROSTER_REVISION='roster_revision_20261210_dpd_design'
def roster_brand(text):
    text=re.sub(r'Miami[\s-]+Dade(?:\s+Police\s+Department)?',lambda m:'Dallas Police Department' if 'police' in m.group(0).lower() else 'Dallas',text,flags=re.I)
    text=re.sub(r'\bAtlantic Coast (?:Roleplay|RP)\b','Heart of Texas Roleplay',text,flags=re.I)
    return re.sub(r'\bMDPD\b','DPD',text)

def dpd_roster_pdf(raw):
    logo=Path(__file__).resolve().parent/'static'/'dpd-badge-approved.png'
    assert logo.is_file(),'Approved Dallas badge is unavailable'
    navy=(.035,.10,.22);blue=(.08,.20,.37);silver=(.82,.87,.93)
    ink=(.10,.15,.23);muted=(.31,.39,.50)
    def tokens(ss):
        return Counter(t for s in ss for t in s.split())
    with fitz.open(stream=raw,filetype='pdf') as source, fitz.open() as result:
        assert 1<=len(source)<=50,'Unsupported roster page count'
        for index,old in enumerate(source):
            width,height=old.rect.width,old.rect.height
            assert 650<=width<=1200 and 450<=height<=1000 and old.rotation==0,'Unsupported roster dimensions'
            allspans=[s for s in spans(old) if s['text'].strip()]
            body=[s for s in allspans if s['origin'][1]>=60]
            head=[s for s in allspans if s['origin'][1]<60]
            assert len(body)>=8,'Roster is not readable as text'
            page=result.new_page(width=width,height=height+75)
            page.draw_rect(fitz.Rect(0,0,width,96),color=None,fill=navy)
            page.draw_rect(fitz.Rect(0,96,width,101),color=None,fill=silver)
            page.insert_image(fitz.Rect(24,10,94,88),filename=str(logo),keep_proportion=True)
            page.insert_text((111,28),'DALLAS POLICE DEPARTMENT',fontname='hebo',fontsize=19,color=(1,1,1))
            page.insert_text((111,50),'PERSONNEL ROSTER',fontname='hebo',fontsize=14,color=(.85,.90,.98))
            page.insert_text((111,70),'HEART OF TEXAS ROLEPLAY  |  OFFICE OF COMMAND STAFF',fontname='helv',fontsize=9,color=(.82,.87,.93))
            # Preserve source summary and metadata, rather than inventing personnel totals.
            summary=[roster_brand(s['text'].strip()) for s in head if re.search(r'\b(positions|active|vacant|inactive|updated|as of|revision|page)\b',s['text'],re.I)]
            for j,line in enumerate(summary[:3]):
                size=min(10,(width-32)/max(fitz.get_text_length(line,fontname='helv',fontsize=1),1))
                tw=fitz.get_text_length(line,fontname='helv',fontsize=size)
                page.insert_text((width-24-tw,109+j*10),line,fontname='helv',fontsize=size,color=muted)
            rows=[]
            for s in sorted(body,key=lambda s:(s['origin'][1],s['origin'][0])):
                if not rows or abs(s['origin'][1]-rows[-1][0]['origin'][1])>1.2:rows.append([s])
                else:rows[-1].append(s)
            for ri,row in enumerate(rows):
                row.sort(key=lambda s:s['origin'][0])
                y=row[0]['origin'][1]+75
                status=any(norm(s['text']) in ('active','inactive','vacant') for s in row)
                headings=any(norm(s['text']) in ('callsign','name','rank','status','personnelname','position') for s in row)
                band=status or headings
                if band:
                    rect=fitz.Rect(22,y-max(s['size'] for s in row)-2,width-22,y+3)
                    page.draw_rect(rect,color=None,fill=blue if headings and not status else ((.94,.96,.99) if ri%2==0 else (1,1,1)))
                    if status:page.draw_line((22,y+3),(width-22,y+3),color=silver,width=.35)
                for s in row:
                    value=roster_brand(s['text'])
                    x,baseline=s['origin'];baseline+=75
                    bold=bool(s.get('flags',0)&16) or headings or norm(value) in ('active','inactive','vacant')
                    font='hebo' if bold else 'helv'
                    size=float(s['size'])
                    available=max(2,s['bbox'][2]-s['bbox'][0]+1)
                    textwidth=fitz.get_text_length(value,fontname=font,fontsize=size)
                    if textwidth>available:size=max(5,size*available/textwidth)
                    color=(1,1,1) if headings and not status else ink
                    if norm(value) in ('active','inactive','vacant'):
                        color={'active':(.04,.36,.24),'inactive':(.63,.14,.19),'vacant':(.37,.43,.52)}[norm(value)]
                    page.insert_text((x,baseline),value,fontname=font,fontsize=size,color=color)
            # Verify every body token (including names, ranks, callsigns and statuses).
            expected=tokens(roster_brand(s['text']) for s in body)
            actual=tokens(s['text'] for s in spans(page) if s['origin'][1]>=135-0.1)
            # Header metadata is above the personnel table.
            assert actual==expected,'Roster data verification failed'
        result.set_metadata({'title':'Dallas Police Department | Personnel Roster','author':'Heart of Texas Roleplay','subject':'Office of Command Staff'})
        return result.tobytes(garbage=4,deflate=True)

_original_roster_apply=apply
def apply(c,now):
    _original_roster_apply(c,now)
    if c.execute('SELECT 1 FROM settings WHERE key=?',(DPD_ROSTER_REVISION,)).fetchone():return
    record=c.execute("SELECT value FROM settings WHERE key='roster_pdf'").fetchone()
    if not record:return
    try:
        raw=base64.b64decode(record[0],validate=True)
        new=dpd_roster_pdf(raw)
        assert len(new)<=2097152,'Redesigned roster exceeds upload limit'
    except Exception as e:
        print('[DPD] Roster redesign skipped safely: '+(str(e) if isinstance(e,AssertionError) else type(e).__name__),flush=True)
        return
    c.execute("INSERT OR IGNORE INTO settings(key,value) VALUES(?,?)",(DPD_ROSTER_REVISION+'_original_pdf',record[0]))
    c.execute("INSERT OR REPLACE INTO settings(key,value) VALUES('roster_pdf',?)",(base64.b64encode(new).decode('ascii'),))
    c.execute("INSERT OR REPLACE INTO settings(key,value) VALUES('roster_pdf_updated',?)",(now(),))
    c.execute("INSERT INTO settings(key,value) VALUES(?,?)",(DPD_ROSTER_REVISION,now()))
    print('[DPD] Roster redesign applied: approved Dallas badge, navy/silver layout; personnel data verified',flush=True)


# Move Richards to the existing Captain slot, preserving other personnel.
_previous_apply=apply
def apply(c,now):
    _previous_apply(c,now)
    key='roster_revision_20261211_richards_captain'
    if c.execute('SELECT 1 FROM settings WHERE key=?',(key,)).fetchone():return
    record=c.execute("SELECT value FROM settings WHERE key='roster_pdf'").fetchone()
    if not record:return
    try:
        with fitz.open(stream=base64.b64decode(record[0],validate=True),filetype='pdf') as doc:
            rows={}
            for i,page in enumerate(doc):
                ss=spans(page)
                for call in ('1L-04','1L-05'):
                    for s in ss:
                        if s['text'].strip()==call:
                            assert call not in rows,'Duplicate callsign'
                            rows[call]=(i,[v for v in ss if abs(v['origin'][1]-s['origin'][1])<1.2])
            assert len(rows)==2,'Command slots missing'
            i,old=rows['1L-04'];j,new=rows['1L-05']
            def one(row,values):
                matches=[s for s in row if norm(s['text']) in values]
                assert len(matches)==1,'Unexpected command row'
                return matches[0]
            name=one(old,('arichards',));vacant= min((s for s in new if norm(s['text'])=='vacant'),key=lambda s:abs(s['origin'][0]-name['origin'][0]))
            # Vacancy may also appear in status; select name by matching column.
            assert abs(vacant['origin'][0]-name['origin'][0]) < abs(vacant['origin'][0]-one(old,('active',))['origin'][0]),'Vacant name not distinguishable from status'
            oldstatus=one(old,('active',))
            newstatus=[s for s in new if norm(s['text'])=='vacant' and s is not vacant]
            assert len(newstatus)==1,'Captain status missing'
            edits=[(i,name,'Vacant'),(j,vacant,'A. Richards'),(i,oldstatus,'VACANT'),(j,newstatus[0],'ACTIVE')]
            for pi in {i,j}:
                page=doc[pi]
                for idx,s,value in edits:
                    if idx==pi:page.add_redact_annot(fitz.Rect(s['bbox']),fill=False,cross_out=False)
                page.apply_redactions(images=0,graphics=0,text=0)
                for idx,s,value in edits:
                    if idx!=pi:continue
                    font='hebo' if s.get('flags',0)&16 else 'helv'
                    size=s['size'];x,y=s['origin']
                    color=(.10,.15,.23)
                    if value in ('ACTIVE','VACANT'):
                        color=(.04,.36,.24) if value=='ACTIVE' else (.37,.43,.52)
                        x=(s['bbox'][0]+s['bbox'][2]-fitz.get_text_length(value,fontname=font,fontsize=size))/2
                    page.insert_text((x,y),value,fontname=font,fontsize=size,color=color)
            result=doc.tobytes(garbage=4,deflate=True)
            assert len(result)<=2097152
        with fitz.open(stream=result,filetype='pdf') as check:
            for call,expected in [('1L-04','vacant'),('1L-05','arichards')]:
                pi,row=rows[call]
                y=next(s['origin'][1] for s in row if s['text'].strip()==call)
                assert expected in [norm(s['text']) for s in spans(check[pi]) if abs(s['origin'][1]-y)<1.2]
    except Exception as e:
        print('[DPD] Richards roster move skipped safely: '+str(e),flush=True);return
    c.execute("INSERT OR IGNORE INTO settings(key,value) VALUES(?,?)",(key+'_original_pdf',record[0]))
    c.execute("INSERT OR REPLACE INTO settings(key,value) VALUES('roster_pdf',?)",(base64.b64encode(result).decode('ascii'),))
    c.execute("INSERT OR REPLACE INTO settings(key,value) VALUES('roster_pdf_updated',?)",(now(),))
    c.execute("INSERT INTO settings(key,value) VALUES(?,?)",(key,now()))
    print('[DPD] Richards roster move applied: Captain 1L-05',flush=True)


_pdf_apply=apply
def apply(c,now):
    _pdf_apply(c,now)
    key='portal_roster_20261211_richards'
    if c.execute('SELECT 1 FROM settings WHERE key=?',(key,)).fetchone():return
    columns={row[1] for row in c.execute('PRAGMA table_info(users)')}
    if not {'id','deleted','active','username','display_name','rank','callsign'}.issubset(columns):return
    matches=c.execute("SELECT id FROM users WHERE deleted=0 AND (lower(username)='arichards' OR lower(replace(replace(display_name,'.',''),' ',''))='arichards')").fetchall()
    if len(matches)!=1:
        print('[DPD] Portal roster update skipped: Richards account not unique',flush=True);return
    uid=matches[0][0]
    if c.execute("SELECT 1 FROM users WHERE deleted=0 AND active=1 AND callsign='1L-05' AND id<>?",(uid,)).fetchone():
        print('[DPD] Portal roster update skipped: callsign already assigned',flush=True);return
    c.execute("UPDATE users SET rank='Captain',callsign='1L-05' WHERE id=?",(uid,))
    c.execute("INSERT INTO settings(key,value) VALUES(?,?)",(key,now()))
    print('[DPD] Main portal roster updated: A. Richards Captain 1L-05',flush=True)
