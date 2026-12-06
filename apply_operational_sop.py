from pathlib import Path
def rep(s,a,b):
    assert s.count(a)==1, 'Operational SOP patch mismatch: '+a[:120]
    return s.replace(a,b,1)

p=Path('app.py');s=p.read_text()
s=rep(s,"2800000 if path=='/api/roster-upload' else 1500000","2800000 if path in ('/api/roster-upload','/api/operational-sop-upload') else 1500000")
s=rep(s,"        if a=='personnel-ride-create':",'''        if a=='operational-sop-upload':
            require(division_center.command_clearance(u,ROLE_LEVELS),'Captain+ required.',403)
            encoded=d.get('pdf','')
            require(isinstance(encoded,str) and len(encoded)<=2796304,'PDF must be under 2 MB.',400)
            try: raw=base64.b64decode(encoded,validate=True)
            except (ValueError,binascii.Error): raise APIError('Invalid PDF encoding.',400)
            require(0<len(raw)<=2097152 and raw.startswith(b'%PDF-') and b'%%EOF' in raw[-2048:],'Choose a valid PDF under 2 MB.',400)
            count=roster_count(raw)
            require(count>0,'PDF must be readable and have at most 50 pages.',400)
            version=str(d.get('version','')).strip()
            revision=str(d.get('revision','')).strip()
            require(bool(re.fullmatch(r'V[0-9]{1,3}[.][0-9]{1,3}',version)),'Enter a version such as V2.01.',400)
            require(bool(re.fullmatch(r'[0-9]{1,2}/[0-9]{1,2}/[0-9]{4}',revision)),'Enter a revision date as M/D/YYYY.',400)
            from datetime import datetime as sop_datetime
            try: sop_datetime.strptime(revision,'%m/%d/%Y')
            except ValueError: raise APIError('Invalid revision date.',400)
            require(d.get('certify')=='yes','Confirm command approval.',400)
            # Atomic replacement in the existing persistent database; do not delete bundled legacy PDF.
            for key,value in [('operational_sop_pdf',encoded),('operational_sop_version',version),('operational_sop_revision',revision),('operational_sop_pages',str(count)),('operational_sop_updated',now())]:
                c.execute("INSERT OR REPLACE INTO settings(key,value) VALUES(?,?)",(key,value))
            audit(c,u,'Operational SOP published',version+' | '+revision); return
        if a=='personnel-ride-create':''')
s=rep(s,"        out['personnel_unit']=personnel_unit.state(c,u,ROLE_LEVELS,rows)",'''        out['personnel_unit']=personnel_unit.state(c,u,ROLE_LEVELS,rows)
        out['operational_sop']={'command':division_center.command_clearance(u,ROLE_LEVELS)}
        for key in ('version','revision','pages','updated'):
            record=one(c,"SELECT value FROM settings WHERE key=?",('operational_sop_'+key,))
            out['operational_sop'][key]=record['value'] if record else None''')
s=rep(s,"                if method=='GET' and (path=='/api/sop-original.pdf'","""                if method=='GET' and path in ('/api/operational-sop.pdf','/api/sop-original.pdf'):
                    record=one(c,"SELECT value FROM settings WHERE key='operational_sop_pdf'")
                    if record:
                        data=base64.b64decode(record['value'],validate=True)
                        self.send_response(200); self.send_header('Content-Type','application/pdf')
                        self.send_header('Content-Disposition','inline; filename="MDPD-Standard-Operational-Procedures.pdf"')
                        self.send_header('Cache-Control','private, no-store'); self.send_header('X-Content-Type-Options','nosniff')
                        self.send_header('Content-Length',str(len(data))); self.end_headers(); self.wfile.write(data); return
                    if path=='/api/operational-sop.pdf': raise APIError('Operational SOP not yet published.',404)
                if method=='GET' and (path=='/api/sop-original.pdf'""")
p.write_text(s)
p=Path('static/app.js');s=p.read_text()
s=rep(s,'${view()}</main>','${page==="SOP Library"?operationalSopLibrary():view()}</main>')
s=rep(s,"case 'roster-upload':","""case 'operational-sop-upload':if(!S.operational_sop?.command)return;modal('Publish operational SOP','operational-sop-upload','<div class="wide"><label>Signed SOP PDF (maximum 2 MB)</label><input name="pdf" type="file" accept="application/pdf,.pdf" required></div><div><label>Version</label><input name="version" value="V2.01" required></div><div><label>Revision date (M/D/YYYY)</label><input name="revision" value="12/5/2026" required></div><div class="wide"><label><input type="checkbox" name="certify" value="yes" required> I confirm command approval and authorize replacement of the current operational SOP.</label></div>','','Publish replacement','The signed PDF will replace the current operational SOP for all signed-in personnel. Other policies are not changed.');return;
case 'roster-upload':""")
s=rep(s,"if(f.dataset.endpoint==='roster-upload'){const file=d.pdf","if(['roster-upload','operational-sop-upload'].includes(f.dataset.endpoint)){const file=d.pdf")
s+='\n'+Path('operational_sop_ui.js').read_text()+'\n'
p.write_text(s)
p=Path('static/index.html');s=p.read_text();p.write_text(rep(s,'/app.js?v=ride-loa-43','/app.js?v=operational-sop-44'))
print('Operational SOP replacement control enabled; existing document remains until command publishes.')
