from pathlib import Path
import subprocess
def rep(s,a,b):
    assert s.count(a)==1,'FTO source mismatch: '+a[:120]
    return s.replace(a,b,1)
subprocess.run(['python','build_training_sop.py'],check=True)
p=Path('app.py');s=p.read_text()
s=rep(s,'import police_review','import police_review\nimport fto')
s=rep(s,'        police_review.migrate(c)','        police_review.migrate(c)\n        fto.migrate(c)')
s=rep(s,'        return out\n    def mutate',"        out['fto']=fto.state(c,u,ROLE_LEVELS,rows)\n        return out\n    def mutate")
s=rep(s,"        if a=='police-report-create':","        if a.startswith('fto-'):\n            return fto.mutate(a,c,u,d,ROLE_LEVELS,require,one,integer,audit,now)\n        if a=='police-report-create':")
anchor="                if method=='GET' and (path=='/api/radio-sop.pdf'"
s=rep(s,anchor,"""                if method=='GET' and (path=='/api/training-sop.pdf' or re.fullmatch(r'/api/training-sop-page/[0-9]{1,2}',path)):
                    full=fto.trainer(c,u,ROLE_LEVELS)
                    if path.endswith('.pdf'):
                        asset=ROOT/'policy'/('MDPD-Training-SOP.pdf' if full else 'MDPD-Training-Trainee.pdf'); mime='application/pdf'
                    else:
                        page=int(path.rsplit('/',1)[1]); require(1<=page<=(10 if full else 9),'Page not found or instructor access required.',404)
                        asset=ROOT/'policy'/'training_pages'/f'{page}.png'; mime='image/png'
                    data=asset.read_bytes(); self.send_response(200); self.send_header('Content-Type',mime)
                    self.send_header('Content-Length',str(len(data))); self.send_header('Cache-Control','private, no-store')
                    self.send_header('X-Content-Type-Options','nosniff')
                    if mime=='application/pdf': self.send_header('Content-Disposition','inline; filename="MDPD-Training-SOP.pdf"')
                    self.end_headers(); self.wfile.write(data); return
                if method=='GET' and (path=='/api/radio-sop.pdf'""")
p.write_text(s)
p=Path('static/app.js');s=p.read_text()
s=rep(s,"(policeAccess()?[['Reports','Radio SOP']]:[])","(policeAccess()?[['Reports','Radio SOP']]:[]),[...(S.fto?.trainer?['Evaluation Writing']:[]),'Training Scores','Training SOP']")
s=rep(s,"g.includes('Reports')?'MDPD - POLICE'","g.includes('Training Scores')?'FTO':g.includes('Reports')?'MDPD - POLICE'")
s=rep(s,"case 'Radio SOP':","case 'Evaluation Writing':return ftoEvaluationView();\ncase 'Training Scores':return ftoScoreView();\ncase 'Training SOP':return ftoSopView();\ncase 'Radio SOP':")
p.write_text(s+'\n'+Path('fto_ui.js').read_text())
p=Path('static/index.html');s=p.read_text();p.write_text(rep(s,'/app.js?v=radio-sop-1','/app.js?v=fto-1'))
