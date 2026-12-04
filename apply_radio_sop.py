from pathlib import Path
import subprocess,json
def rep(s,a,b):
    assert s.count(a)==1,'Radio SOP patch mismatch: '+a[:100]
    return s.replace(a,b,1)
subprocess.run(['python','build_radio_sop.py'],check=True)
pdf=Path('policy/MDPD-Radio-SOP.pdf')
assert pdf.read_bytes().startswith(b'%PDF')
info=subprocess.check_output(['pdfinfo',str(pdf)],text=True)
assert any(line.split()[-1]=='4' for line in info.splitlines() if line.startswith('Pages:'))
plain=subprocess.check_output(['pdftotext','-layout',str(pdf),'-'],text=True)
d=json.loads(Path('radio_sop.json').read_text())
assert len(d['codes'])==101
for key,value in d['codes']+d['responses']+d['signals']+d['phonetic']+d['control']:
    assert key in plain and value in plain,(key,value)
for v in d['regulations']: assert v in plain,v
for key,value in d['examples']: assert key in plain and value in plain,(key,value)
folder=Path('policy/radio_pages');folder.mkdir(exist_ok=True)
for i in range(1,5):
    subprocess.run(['pdftoppm','-f',str(i),'-l',str(i),'-scale-to','1450','-singlefile','-png',str(pdf),str(folder/i.__str__())],check=True)
p=Path('app.py');s=p.read_text()
anchor="                if method=='GET' and (path=='/api/sop-original.pdf'"
s=rep(s,anchor,"""                if method=='GET' and (path=='/api/radio-sop.pdf' or re.fullmatch(r'/api/radio-sop-page/[0-9]{1,2}',path)):
                    require(police_reports.allowed(u,ROLE_LEVELS),'Police Officer rank or higher is required.',403)
                    if path.endswith('.pdf'):
                        asset=ROOT/'policy'/'MDPD-Radio-SOP.pdf'; mime='application/pdf'
                    else:
                        page=int(path.rsplit('/',1)[1]); require(1<=page<=4,'Page not found.',404)
                        asset=ROOT/'policy'/'radio_pages'/f'{page}.png'; mime='image/png'
                    data=asset.read_bytes(); self.send_response(200); self.send_header('Content-Type',mime)
                    self.send_header('Content-Length',str(len(data))); self.send_header('Cache-Control','private, no-store')
                    self.send_header('X-Content-Type-Options','nosniff'); self.send_header('Referrer-Policy','no-referrer')
                    if mime=='application/pdf': self.send_header('Content-Disposition','inline; filename="MDPD-Radio-SOP.pdf"')
                    self.end_headers(); self.wfile.write(data); return
                if method=='GET' and (path=='/api/sop-original.pdf'""") 
p.write_text(s)
p=Path('static/app.js');s=p.read_text()
s=rep(s,"(policeAccess()?[['Reports']]:[])","(policeAccess()?[['Reports','Radio SOP']]:[])")
s=rep(s,"case 'Reports':return policeReportView();","case 'Reports':return policeReportView();\ncase 'Radio SOP':return policeAccess()?radioSopView():empty('Access restricted.');")
s+='\n'+Path('radio_sop_ui.js').read_text()+'\n'
p.write_text(s)
p=Path('static/index.html');s=p.read_text()
s=rep(s,'/app.js?v=police-review-1','/app.js?v=radio-sop-1')
p.write_text(s)
print('Radio SOP: 101 codes, response codes, signals, alphabet, examples and regulations verified; four page previews generated.')
