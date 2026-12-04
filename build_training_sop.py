"""Re-typeset the uploaded ten-page training module with the MDPD palette."""
from pathlib import Path
import json,re,subprocess
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.pdfmetrics import stringWidth
P=json.loads(Path('training_source.json').read_text())
assert len(P)==10
dark='#123c2a'; green='#23573d'; gold='#d4af52'; ink='#182b21'; muted='#4d6255'; pale='#e8efe9'
titles=['Training Module','Orientation & standards','Radio & dispatch','Patrol & traffic roleplay','Incident management','Reporting & accountability','FTO progression','Practical evaluation','Academy review','Completion & clearance']
def draw(c,x,y,t,font='Helvetica',size=10,color=ink):
    c.setFillColor(HexColor(color));c.setFont(font,size);c.drawString(x,y,t)
def box(c,x,y,w,h,col):
    c.setFillColor(HexColor(col));c.rect(x,y,w,h,fill=1,stroke=0)
def make(path,n):
    c=canvas.Canvas(str(path),pagesize=(612,792));c.setTitle('MDPD Training SOP')
    for i,raw in enumerate(P[:n]):
        lines=raw.splitlines()
        box(c,0,688,612,104,dark);box(c,0,688,7,104,gold)
        draw(c,36,763,'ATLANTIC COAST ROLEPLAY / MIAMI DADE POLICE DEPARTMENT','Helvetica-Bold',10,'#ffffff')
        draw(c,36,745,'FIELD TRAINING OPERATIONS  |  VERSION 1.0','Helvetica-Bold',9,gold)
        draw(c,36,710,titles[i],'Helvetica-Bold',25,'#ffffff')
        box(c,36,42,540,1,'#c8d5cb')
        draw(c,36,28,'ACRP MDPD / ROLEPLAY TRAINING ONLY','Helvetica-Bold',8,muted)
        draw(c,363,28,f'PENDING COMMAND APPROVAL  |  {i+1:02d} / {n:02d}','Helvetica-Bold',8,muted)
        # Preserve all source body lines, including table columns, assessment blanks and answer key.
        if i:
            lines=[l for l in lines if not l.startswith('ACRP / MDPD / TRAINING TEAM') and not l.startswith('ACRP MDPD / ROLEPLAY TRAINING ONLY') and l.strip()!=titles[i]]
        else:
            lines=[l for l in lines if l.strip() not in ('ATLANTIC COAST ROLEPLAY','MIAMI DADE','TRAINING','MODULE','PD') and not l.startswith('POLICE DEPARTMENT')]
        while lines and not lines[0].strip():lines.pop(0)
        while lines and not lines[-1].strip():lines.pop()
        # Keep a single blank between groups, and preserve extra writing space on form pages.
        compact=[]
        for l in lines:
            if l.strip() or not compact or compact[-1].strip():compact.append(l)
        lines=compact
        weight=sum(1 if l.strip() else .65 for l in lines)
        step=min(17,610/max(weight,1));y=667
        for l in lines:
            if not l.strip():y-=step*.65;continue
            stripped=l.strip()
            multi=bool(re.search(r'\S {3,}\S',stripped))
            heading=(not multi and (stripped.isupper() or stripped in ('Instructor teaching points','Completion standard','Instructor preparation','Training team responsibilities','Patrol readiness','Traffic interaction','Scene management','Custody & pursuit roleplay','CAD & reports','Professional responsibility')))
            if heading:
                box(c,36,y-4,540,step*.85,pale)
                draw(c,42,y,stripped,'Helvetica-Bold',min(10,step*.77),green)
            elif multi:
                # Fixed-width columns for the original source tables.
                font='Courier';size=min(9.5,step*.8,540/max(stringWidth(l,font,1),1))
                draw(c,36,y,l,font,size,ink)
            else:
                font='Helvetica';size=min(10.8,step*.82,540/max(stringWidth(l,font,1),1))
                draw(c,36,y,l,font,size,ink)
            y-=step
        assert y>=48,(i,y)
        c.showPage()
    c.save()
root=Path('policy');root.mkdir(exist_ok=True)
full=root/'MDPD-Training-SOP.pdf';make(full,10);make(root/'MDPD-Training-Trainee.pdf',9)
folder=root/'training_pages';folder.mkdir(exist_ok=True)
for i in range(1,11):
    subprocess.run(['pdftoppm','-f',str(i),'-l',str(i),'-scale-to','1450','-singlefile','-png',str(full),str(folder/str(i))],check=True)
assert 'Pages:           10' in subprocess.check_output(['pdfinfo',str(full)],text=True)
