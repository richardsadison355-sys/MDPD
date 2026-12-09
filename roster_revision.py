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
        vi,vy,vr=find_call('1L-03')
        assert any(norm(s['text'])=='deputychief' for s in vr),'Deputy Chief mismatch'
        names=[s for s in vr if name_lo<=s['origin'][0]<name_hi and s['text'].strip()]
        assert not names or (len(names)==1 and norm(names[0]['text'])=='jvasquez'),'Deputy Chief position occupied'
        sn=[(i,s) for i,ss in enumerate(data) for s in ss if norm(s['text'])=='jsnugs' and name_lo<=s['origin'][0]<name_hi]
        assert len(sn)==1,'Snugs name not unique'
        si,ss=sn[0];sy=ss['origin'][1];sr=[v for v in data[si] if abs(v['origin'][1]-sy)<1.2]
        assert any(re.fullmatch(r'1L-?\d+',s['text'].strip()) and call_lo<center(s)<call_hi for s in sr),'Snugs callsign missing'
        def status(row):
            matches=[s for s in row if status_lo<center(s)<status_hi and norm(s['text']) in ('active','inactive','vacant')]
            assert len(matches)==1,'Status not unique'
            return matches[0]
        vs,st=status(vr),status(sr)
        assert norm(vs['text']) in ('vacant','active'),'Deputy Chief unexpected status'
        assert names or norm(vs['text'])=='vacant','Unnamed active Deputy Chief'
        delta={'active':0,'inactive':0,'vacant':0}
        changes={}
        def plan(i,s,value,kind):changes.setdefault(i,[]).append((s,value,kind))
        for i,s,new in [(vi,vs,'ACTIVE'),(si,st,'INACTIVE')]:
            old=norm(s['text']);target=new.lower()
            if old!=target:delta[old]-=1;delta[target]+=1;plan(i,s,new,'status')
        if not names:changes.setdefault(vi,[]).append(({'origin':(name_x,vy),'size':name_size},'J. Vasquez','name'))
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
                        baseline=vy if i==vi and norm(s['text'])==norm(vs['text']) else sy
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
        for i,y,name,status in [(vi,vy,'jvasquez','active'),(si,sy,'jsnugs','inactive')]:
            row=[norm(s['text']) for s in spans(check[i]) if abs(s['origin'][1]-y)<1.2]
            assert name in row and status in row,'Edited row verification failed'
    return result,True

def apply(c,now):
    key='roster_revision_20261209_vasquez_snugs'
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
        c.execute("INSERT OR IGNORE INTO settings(key,value) VALUES('roster_revision_20261209_original_pdf',?)",(record[0],))
        c.execute("INSERT OR REPLACE INTO settings(key,value) VALUES('roster_pdf',?)",(base64.b64encode(result).decode('ascii'),))
        c.execute("INSERT OR REPLACE INTO settings(key,value) VALUES('roster_pdf_updated',?)",(now(),))
    c.execute('INSERT INTO settings(key,value) VALUES(?,?)',(key,now()))
    print('[MDPD] Roster revision '+('applied' if changed else 'already present')+': 1L-03 J. Vasquez active; J. Snugs inactive',flush=True)
