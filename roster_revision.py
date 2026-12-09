import re, base64
import fitz

def spans(page):
    return [s for b in page.get_text('dict')['blocks'] for l in b.get('lines',[]) for s in l['spans']]
def norm(s):
    return re.sub(r'[^a-z0-9]','',s.lower())
def center(s):return (s['bbox'][0]+s['bbox'][2])/2

def revised(raw):
    with fitz.open(stream=raw,filetype='pdf') as doc:
        assert 1<=len(doc)<=50 and all(abs(p.rect.width-792)<1 and abs(p.rect.height-612)<1 and p.rotation==0 for p in doc),'Unsupported roster layout'
        data=[spans(p) for p in doc]
        def find_call(call):
            matches=[(i,s) for i,ss in enumerate(data) for s in ss if s['text'].strip()==call and 100<center(s)<145]
            assert len(matches)==1,'Callsign not unique'
            i,s=matches[0];y=s['origin'][1]
            row=[v for v in data[i] if abs(v['origin'][1]-y)<.7]
            return i,y,row
        vi,vy,vr=find_call('1L-03')
        assert any(norm(s['text'])=='deputychief' for s in vr),'Deputy Chief mismatch'
        names=[s for s in vr if 29<=s['origin'][0]<100 and s['text'].strip()]
        assert not names or (len(names)==1 and norm(names[0]['text'])=='jvasquez'),'Deputy Chief position occupied'
        sn=[(i,s) for i,ss in enumerate(data) for s in ss if norm(s['text'])=='jsnugs' and 29<=s['origin'][0]<100]
        assert len(sn)==1,'Snugs name not unique'
        si,ss=sn[0];sy=ss['origin'][1];sr=[v for v in data[si] if abs(v['origin'][1]-sy)<.7]
        assert any(re.fullmatch(r'1L-?\d+',s['text'].strip()) and 100<center(s)<145 for s in sr),'Snugs callsign missing'
        def status(row):
            matches=[s for s in row if 508<center(s)<555 and norm(s['text']) in ('active','inactive','vacant')]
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
        if not names:changes.setdefault(vi,[]).append(({'origin':(33,vy),'size':8},'J. Vasquez','name'))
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
                    assert abs(size-8)<.5,'Unexpected status font size'
                    fill=(.863,.933,.894) if value=='ACTIVE' else (.94,.88,.88)
                    color=(.129,.337,.231) if value=='ACTIVE' else (.55,.13,.16)
                    page.draw_rect(fitz.Rect(508,y-8.75,555,y+4.75),color=None,fill=fill,overlay=True)
                    x=531.5-fitz.get_text_length(value,fontname='hebo',fontsize=size)/2
                    page.insert_text((x,y),value,fontname='hebo',fontsize=size,color=color)
                elif kind=='summary':
                    x=s['bbox'][2]-fitz.get_text_length(value,fontname='helv',fontsize=size)
                    assert x>400,'Summary would overlap title'
                    page.insert_text((x,y),value,fontname='helv',fontsize=size,color=(.384,.420,.451))
                else:page.insert_text((x,y),value,fontname='helv',fontsize=size,color=(.145,.165,.188))
        result=doc.tobytes(garbage=4,deflate=True)
    with fitz.open(stream=result,filetype='pdf') as check:
        for i,y,name,status in [(vi,vy,'jvasquez','active'),(si,sy,'jsnugs','inactive')]:
            row=[norm(s['text']) for s in spans(check[i]) if abs(s['origin'][1]-y)<.7]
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
        c.execute("INSERT OR REPLACE INTO settings(key,value) VALUES('roster_pdf',?)",(base64.b64encode(result).decode('ascii'),))
        c.execute("INSERT OR REPLACE INTO settings(key,value) VALUES('roster_pdf_updated',?)",(now(),))
    c.execute('INSERT INTO settings(key,value) VALUES(?,?)',(key,now()))
    print('[MDPD] Roster revision '+('applied' if changed else 'already present')+': 1L-03 J. Vasquez active; J. Snugs inactive',flush=True)
