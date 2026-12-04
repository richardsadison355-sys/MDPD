from pathlib import Path
js=Path('static/app.js'); css=Path('static/style.css'); html=Path('static/index.html')
s=js.read_text()
def replace(old,new):
    global s
    assert s.count(old)==1, 'Unexpected source: '+old[:80]
    s=s.replace(old,new)
replace('r.map(c=>`<td>${c}</td>`)', 'r.map((c,i)=>`<td data-label="${esc(heads[i])}">${c}</td>`)')
replace('<main class="main">${view()}</main></div></div>', '''<main class="main">${view()}</main><nav class="phone-tabs" aria-label="Mobile navigation">${[['Overview','⌂','Home'],['Roster','☷','Roster'],['SOP Library','▤','SOP'],['Messages','✉','Inbox']].map(([p,icon,label])=>`<button data-action="nav" data-id="${p}" ${page===p?'aria-current="page"':''}><span aria-hidden="true">${icon}</span>${label}${p==='Messages'&&unread?` (${unread})`:''}</button>`).join('')}<button data-action="mobile" aria-label="More navigation"><span aria-hidden="true">☰</span>More</button></nav></div><button class="phone-scrim" data-action="mobile" aria-label="Close menu"></button></div>''')
replace("case 'nav':page=id;render();return;case 'mobile':$('.sidebar').classList.toggle('open');return;", "case 'nav':page=id;render();window.scrollTo(0,0);return;case 'mobile':{const open=$('.sidebar').classList.toggle('open');$('.shell').classList.toggle('drawer-open',open);return;}")
replace('<details class="sop-accessible"><summary>', '<details class="sop-accessible" ${matchMedia("(max-width: 850px)").matches?"open":""}><summary>')
js.write_text(s)
css.write_text(css.read_text()+'''
.phone-tabs,.phone-scrim{display:none}
@media(max-width:850px){
.shell{display:block;min-height:100dvh}.content{padding-bottom:calc(76px + env(safe-area-inset-bottom))}.topbar{position:sticky;top:0;z-index:5;background:white;padding:calc(10px + env(safe-area-inset-top)) 14px 10px;box-shadow:0 1px 5px #0001;flex-wrap:nowrap}.topbar>div:last-child{text-align:right;font-size:12px}.topbar .eyebrow{font-size:9px;letter-spacing:.6px}.topbar .tag{display:none}.topbar .mobile-nav{display:none}.main{padding:18px 12px}.heading h2{font-size:23px}.heading .actions{width:100%}.heading .actions:empty{display:none}.heading .actions button{flex:1}.grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}.grid>.card:not(.stat){grid-column:1/-1}.stat{padding:12px}.stat strong{font-size:26px}.stat .muted{font-size:12px}.phone-tabs{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));position:fixed;z-index:10;bottom:0;left:0;right:0;background:white;border-top:1px solid var(--line);padding:6px 4px calc(6px + env(safe-area-inset-bottom));box-shadow:0 -3px 18px #0001}.phone-tabs button{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;border:0;background:white;font-size:11px;padding:5px 2px;min-height:52px;color:#565b62}.phone-tabs button span{font-size:22px;line-height:1}.phone-tabs button[aria-current=page]{background:#e5e7eb;color:#202124}.sidebar.open{display:flex;position:fixed;z-index:15;top:0;bottom:0;left:0;width:min(320px,85vw);height:100dvh;max-height:none;padding:calc(16px + env(safe-area-inset-top)) 14px calc(16px + env(safe-area-inset-bottom));overflow:auto;box-shadow:8px 0 30px #0003}.drawer-open .phone-scrim{display:block;position:fixed;inset:0;z-index:14;border:0;border-radius:0;background:#0007}.sidebar .navbtn{min-height:44px}.tablewrap{border:0;overflow:visible}.tablewrap table,.tablewrap tbody{display:block;background:transparent}.tablewrap thead{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}.tablewrap tr{display:block;background:white;border:1px solid var(--line);border-radius:12px;margin:0 0 12px;padding:8px 12px}.tablewrap tr[hidden]{display:none}.tablewrap td{display:grid;grid-template-columns:minmax(85px,35%) minmax(0,1fr);gap:8px;white-space:normal;overflow-wrap:anywhere;padding:8px 0;align-items:center}.tablewrap td:before{content:attr(data-label);font-size:11px;font-weight:700;color:var(--muted)}.tablewrap td:last-child{border-bottom:0}.tablewrap td button{min-height:44px}.tablewrap td .actions{gap:6px}.public-banner+.hero{padding:16px 12px;gap:20px}.hero>.panel{grid-row:1;box-shadow:none}.hero h1{font-size:30px}.hero p{font-size:15px}.public-features{padding:0 12px 24px}.pubnav .brand-image{width:110px}.pubnav .brand-name{font-size:14px}dialog{width:100%;max-width:100%;margin:auto 0 0;border-radius:18px 18px 0 0;padding:18px 14px calc(18px + env(safe-area-inset-bottom));max-height:90dvh}.formgrid{grid-template-columns:minmax(0,1fr)}#toast{bottom:calc(78px + env(safe-area-inset-bottom))}.sop-reader .sop-text{font-size:15px}.sop-reader .sop-pages figure{scroll-margin-top:110px}
}
''')
html.write_text(html.read_text().replace('initial-scale=1','initial-scale=1,viewport-fit=cover'))


# Administration and authenticated PDF roster.
p=Path('app.py'); s=p.read_text()
def rep(s,a,b):
    assert a in s,a
    return s.replace(a,b,1)
s=rep(s,'import os, sqlite3,','import base64, binascii, os, sqlite3,')
s=rep(s,'0<length<=100000',"0<length<=(2800000 if path=='/api/roster-upload' else 100000)")
s=rep(s,"                if method=='GET' and (path=='/api/sop-original.pdf'", """                if method=='GET' and path=='/api/roster.pdf':
                    record=one(c,"SELECT value FROM settings WHERE key='roster_pdf'")
                    require(record,'Roster PDF has not been uploaded.',404)
                    data=base64.b64decode(record['value'],validate=True)
                    self.send_response(200); self.send_header('Content-Type','application/pdf'); self.send_header('Content-Disposition','inline; filename="MDPD-Personnel-Roster.pdf"'); self.send_header('Cache-Control','private, no-store'); self.send_header('X-Content-Type-Options','nosniff'); self.send_header('Content-Length',str(len(data))); self.end_headers(); self.wfile.write(data); return
                if method=='GET' and (path=='/api/sop-original.pdf'""")
s=rep(s,'        return out\n    def mutate', '''        out['roster_pdf_updated']=(one(c,"SELECT value FROM settings WHERE key='roster_pdf_updated'") or {}).get('value')
        return out
    def mutate''')
s=rep(s,"        if a=='profile-name':",'''        if a=='roster-upload':
            require(n>=5)
            encoded=d.get('pdf',''); require(isinstance(encoded,str) and len(encoded)<=2796304,'PDF must be under 2 MB.',400)
            try: raw=base64.b64decode(encoded,validate=True)
            except (ValueError,binascii.Error): raise APIError('Invalid PDF encoding.',400)
            require(0<len(raw)<=2097152 and raw.startswith(b'%PDF-') and b'%%EOF' in raw[-2048:],'Choose a valid PDF under 2 MB.',400)
            c.execute("INSERT OR REPLACE INTO settings(key,value) VALUES('roster_pdf',?)",(encoded,))
            c.execute("INSERT OR REPLACE INTO settings(key,value) VALUES('roster_pdf_updated',?)",(now(),))
            audit(c,u,'Roster PDF updated','Official personnel roster'); return
        if a=='profile-name':''')
s=rep(s,"import base64, binascii, os, sqlite3,","import base64, binascii, subprocess, tempfile, os, sqlite3,")
s=rep(s,"class Handler(","def roster_count(raw):\n    try:\n        result=subprocess.run(['pdfinfo','-'],input=raw,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,timeout=8,check=True)\n        match=re.search(rb'^Pages:\\s+(\\d+)',result.stdout,re.M)\n        count=int(match.group(1)) if match else 0\n        return count if 1<=count<=50 else 0\n    except (OSError,ValueError,subprocess.SubprocessError): return 0\n\nclass Handler(")
s=rep(s,"                if method=='GET' and path=='/api/roster.pdf':","                if method=='GET' and re.fullmatch(r'/api/roster-page/[0-9]{1,2}',path):\n                    page=int(path.rsplit('/',1)[1])\n                    record=one(c,\"SELECT value FROM settings WHERE key='roster_pdf'\")\n                    require(record,'Roster not published.',404)\n                    raw=base64.b64decode(record['value'],validate=True)\n                    require(1<=page<=roster_count(raw),'Page not found.',404)\n                    try:\n                        with tempfile.TemporaryDirectory() as temp:\n                            source=Path(temp)/'roster.pdf'; source.write_bytes(raw)\n                            output=Path(temp)/'page'\n                            subprocess.run(['pdftoppm','-f',str(page),'-l',str(page),'-scale-to','1800','-singlefile','-png',str(source),str(output)],check=True,timeout=15,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)\n                            data=output.with_suffix('.png').read_bytes()\n                    except (OSError,subprocess.SubprocessError): raise APIError('Unable to render roster page.',422)\n                    self.send_response(200); self.send_header('Content-Type','image/png'); self.send_header('Content-Length',str(len(data))); self.send_header('Cache-Control','private, no-store'); self.send_header('X-Content-Type-Options','nosniff'); self.end_headers(); self.wfile.write(data); return\n                if method=='GET' and path=='/api/roster.pdf':")
s=rep(s,"        return out\n    def mutate","        roster_record=one(c,\"SELECT value FROM settings WHERE key='roster_pdf'\")\n        out['roster_page_count']=roster_count(base64.b64decode(roster_record['value'])) if roster_record else 0\n        return out\n    def mutate")
s=rep(s,"            c.execute(\"INSERT OR REPLACE INTO settings(key,value) VALUES('roster_pdf',?)\",(encoded,))","            require(roster_count(raw)>0,'PDF must be readable and have at most 50 pages.',400)\n            c.execute(\"INSERT OR REPLACE INTO settings(key,value) VALUES('roster_pdf',?)\",(encoded,))")
p.write_text(s)
p=Path('static/app.js');s=p.read_text()
s=rep(s,"'Access Requests','Account Management'","'Administration','Access Requests'")
s=rep(s,"case 'Roster':case 'Account Management':return heading(page,page==='Roster'?'Department personnel and call sign directory.':'Provision, edit, disable and reset personnel accounts.',n()>=5?btn('Create personnel account','account','','primary'):'')",'''case 'Roster':return heading('Official personnel roster','Department roster document · read-only PDF')+`<div class="card"><h3>MDPD Personnel Roster</h3>${S.roster_pdf_updated?`<p class="muted">Updated ${esc(datefmt(S.roster_pdf_updated))} · PDF document</p><div class="actions"><a href="/api/roster.pdf" download="MDPD-Personnel-Roster.pdf">Download PDF</a></div><div class="sop-reader roster-reader"><details class="sop-index"><summary>Jump to a page</summary><ol>${Array.from({length:Number(S.roster_page_count)||0},(_,i)=>`<li><a href="#roster-page-${i+1}">Page ${i+1}</a></li>`).join('')}</ol></details><div class="sop-pages">${Array.from({length:Number(S.roster_page_count)||0},(_,i)=>`<figure id="roster-page-${i+1}"><img src="/api/roster-page/${i+1}?v=${encodeURIComponent(S.roster_pdf_updated)}" alt="Official personnel roster, page ${i+1}" loading="${i===0?'eager':'lazy'}"><figcaption>Page ${i+1} of ${Number(S.roster_page_count)}</figcaption></figure>`).join('')}</div>${S.roster_page_count?'':'<p class="muted">Roster page preview is unavailable. Download the PDF or ask command to re-upload it.</p>'}</div>`:empty('The official roster is awaiting upload by command.')}</div>`;
case 'Administration':if(n()<5)return empty('Access restricted.');return heading('Administration','Provision, edit, disable and reset personnel accounts.',btn('Create personnel account','account','','primary'))+`<div class="card"><h3>Department administration</h3><div class="actions">${btn('Access requests','nav','Access Requests')}${btn('Upload / replace roster PDF','roster-upload')}${btn('Audit logs','nav','Audit Logs')}</div><p class="muted">The roster PDF is separate from login accounts and visible to all signed-in personnel.</p></div>`''')
s=rep(s,"case 'manual-loa':",'''case 'roster-upload':if(n()<5)return;modal('Upload official roster PDF','roster-upload','<div class="wide"><label for="roster-file">Roster PDF (maximum 2 MB)</label><input id="roster-file" name="pdf" type="file" accept="application/pdf,.pdf" required></div>','','Publish roster','This replaces the roster document for all signed-in personnel. It does not change login accounts.');return;
case 'manual-loa':''')
s=rep(s,"try{if(f.dataset.endpoint==='password'","""try{if(f.dataset.endpoint==='roster-upload'){const file=d.pdf;if(!(file instanceof File)||file.size>2097152||!file.size)throw new Error('Choose a PDF under 2 MB.');const bytes=new Uint8Array(await file.arrayBuffer());let binary='';for(let i=0;i<bytes.length;i+=8192)binary+=String.fromCharCode(...bytes.subarray(i,i+8192));d.pdf=btoa(binary);}if(f.dataset.endpoint==='password'""")
p.write_text(s)

css.write_text(css.read_text()+'''\n.roster-reader{width:100%;margin-top:16px;border:1px solid var(--line);border-radius:10px;overflow:hidden;background:#f1f3f5}.roster-reader iframe{display:block;width:100%;height:78vh;min-height:480px;border:0}@media(max-width:850px){.roster-reader iframe{height:70dvh;min-height:360px}}\n''')

# Render uploaded roster as authenticated page images, using the SOP reader layout.
p=Path('app.py');s=p.read_text()
s=rep(s,'import base64, binascii, os, sqlite3,','import fitz\nimport base64, binascii, os, sqlite3,')
s=rep(s,"                if method=='GET' and path=='/api/roster.pdf':",'''                if method=='GET' and re.fullmatch(r'/api/roster-page/[0-9]{1,3}',path):
                    record=one(c,"SELECT value FROM settings WHERE key='roster_pdf'")
                    require(record,'Roster PDF has not been uploaded.',404)
                    with fitz.open(stream=base64.b64decode(record['value'],validate=True),filetype='pdf') as doc:
                        index=int(path.rsplit('/',1)[1])-1
                        require(not doc.needs_pass and 0<=index<min(len(doc),100),'Page not found.',404)
                        page=doc[index]; scale=min(2.0,1600/max(page.rect.width,page.rect.height))
                        data=page.get_pixmap(matrix=fitz.Matrix(scale,scale),alpha=False).tobytes('png')
                    self.send_response(200); self.send_header('Content-Type','image/png'); self.send_header('Cache-Control','private, no-store'); self.send_header('X-Content-Type-Options','nosniff'); self.send_header('Content-Length',str(len(data))); self.end_headers(); self.wfile.write(data); return
                if method=='GET' and path=='/api/roster.pdf':''')
s=rep(s,"        return out\n    def mutate",'''        out['roster_page_count']=0
        if out.get('roster_pdf_updated'):
            record=one(c,"SELECT value FROM settings WHERE key='roster_pdf'")
            if record:
                try:
                    with fitz.open(stream=base64.b64decode(record['value'],validate=True),filetype='pdf') as doc:
                        if not doc.needs_pass: out['roster_page_count']=min(len(doc),100)
                except Exception: pass
        return out
    def mutate''')
s=rep(s,"            c.execute(\"INSERT OR REPLACE INTO settings(key,value) VALUES('roster_pdf',?)\",(encoded,))",'''            try:
                with fitz.open(stream=raw,filetype='pdf') as doc:
                    require(not doc.needs_pass and 1<=len(doc)<=100,'Upload an unlocked PDF with 1–100 pages.',400)
            except (ValueError,RuntimeError): raise APIError('Invalid or unreadable PDF.',400)
            c.execute("INSERT OR REPLACE INTO settings(key,value) VALUES('roster_pdf',?)",(encoded,))''')
p.write_text(s)
p=Path('static/app.js');s=p.read_text()
s=rep(s,'<div class="roster-reader"><iframe title="Official department personnel roster" src="/api/roster.pdf#view=FitH" loading="lazy"></iframe></div><p class="muted">View the official roster directly here. If your device does not support embedded PDFs, use Download PDF.</p>', '''<div class="sop-reader roster-pages">${S.roster_page_count? `<p class="muted">${S.roster_page_count} pages · Official personnel roster</p><div class="sop-pages">${Array.from({length:S.roster_page_count},(_,i)=>`<figure id="roster-page-${i+1}"><img src="/api/roster-page/${i+1}?v=${encodeURIComponent(S.roster_pdf_updated)}" alt="Official roster, page ${i+1} of ${S.roster_page_count}" loading="${i===0?'eager':'lazy'}"><figcaption>Page ${i+1} of ${S.roster_page_count}</figcaption></figure>`).join('')}</div>`:empty('Preview unavailable. Download the original PDF.')}</div>''')
p.write_text(s)
css.write_text(css.read_text()+'\n.roster-pages .sop-pages img{aspect-ratio:auto;height:auto;width:100%;object-fit:contain}\n')

css.write_text(css.read_text()+'''\n.roster-reader{background:transparent;border:0;overflow:visible;max-width:none}.roster-reader .sop-pages img{display:block;width:100%;height:auto}.roster-reader .sop-pages figure{scroll-margin-top:100px}.roster-reader .sop-index a{overflow-wrap:anywhere}\n''')
