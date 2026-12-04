"""Build the Radio SOP PDF from the supplied ACRP manual transcription.
Uses standard PDF fonts, selectable text, no extra runtime dependencies."""
import json
from pathlib import Path

D=json.loads(Path('radio_sop.json').read_text())
C={'dark':'#123c2a','green':'#23573d','gold':'#d4af52','light':'#e8efe9','tan':'#f3e6bf','ink':'#182b21','muted':'#4d6255','white':'#ffffff','line':'#c8d5cb'}
def rgb(k):
    h=C.get(k,k).lstrip('#');return ' '.join(f'{int(h[i:i+2],16)/255:.4f}' for i in (0,2,4))
def esc(s):
    return str(s).replace('\\','\\\\').replace('(','\\(').replace(')','\\)')
class Page:
    def __init__(self): self.ops=[]
    def rect(self,x,y,w,h,c): self.ops.append(f'{rgb(c)} rg {x} {792-y-h} {w} {h} re f')
    def text(self,x,y,s,size=9,c='ink',bold=False):
        self.ops.append(f'BT /F{2 if bold else 1} {size} Tf {rgb(c)} rg 1 0 0 1 {x} {792-y} Tm ({esc(s)}) Tj ET')
    def header(self,no,section,title,sub):
        self.rect(0,0,612,792,'white');self.rect(0,0,612,140,'dark');self.rect(0,0,7,140,'gold')
        self.rect(36,19,45,28,'green');self.text(44,37,'ACRP',12,'white',True)
        self.text(94,31,'MIAMI DADE POLICE DEPARTMENT',11,'white',True)
        self.text(94,45,'OFFICE OF THE COMMAND STAFF',8,'tan',True)
        self.text(450,31,'RADIO SOP / V1.0',9,'tan',True)
        self.text(36,76,f'{no:02d} / {section}',10,'gold',True)
        self.text(36,108,title,27,'white',True);self.text(36,126,sub,10,'tan')
        self.rect(36,747,540,1,'line')
        self.text(36,764,'ACRP / FICTIONAL ROLEPLAY REFERENCE',7.5,'muted',True)
        self.text(344,764,f'PENDING COMMAND APPROVAL  |  {no:02d} / 04',7.5,'muted',True)
    def table(self,x,y,w,rows,rh=20,codew=58,size=8.8):
        self.rect(x,y,w,22,'dark');self.text(x+8,y+14,'CODE',8,'white',True);self.text(x+codew,y+14,'DESCRIPTION',8,'white',True)
        for i,(k,v) in enumerate(rows):
            yy=y+22+i*rh
            if i%2==0:self.rect(x,yy,w,rh,'light')
            self.text(x+8,yy+rh*.70,k,size,'green',True);self.text(x+codew,yy+rh*.70,v,size,'ink')
        self.rect(x,y+22+len(rows)*rh,w,.6,'line')
    def stream(self):return ('\n'.join(self.ops)+'\n').encode('ascii')
pages=[]
for no,lo,mid,hi,caption in [(1,0,25,50,'Use plain language if a radio code is unclear or requires clarification.'),(2,50,76,101,'Maintain clear, concise communications and use your assigned callsign.')]:
    p=Page();p.header(no,'STANDARD RADIO CODES','10-Code Directory',f'Quick reference  |  10-{lo} through 10-{hi-1}')
    p.table(36,163,264,D['codes'][lo:mid],20.4,56,8.4)
    p.table(312,163,264,D['codes'][mid:hi],20.4,56,8.4)
    p.text(36,727,caption,9,'muted',True);pages.append(p)
p=Page();p.header(3,'RESPONSE & UNIT SIGNALS','Operational Reference','Response levels, specialized unit requests and the phonetic alphabet')
p.text(36,165,'RESPONSE CODES',10,'green',True);p.text(312,165,'DEPARTMENTAL UNIT REQUESTS',10,'green',True)
p.table(36,177,264,D['responses'],22,61,8.2);p.table(312,177,264,D['signals'],22,68,8.2)
p.text(36,445,'PHONETIC ALPHABET',12,'green',True)
for i,(k,v) in enumerate(D['phonetic']):
    col,row=divmod(i,9);x=36+col*182;y=459+row*27
    p.rect(x,y,174,23,'light');p.text(x+10,y+15,k,10,'green',True);p.text(x+35,y+15,v,10)
pages.append(p)
p=Page();p.header(4,'COMMUNICATION STANDARDS','Radio Procedures','Practical examples, personnel expectations and document control')
p.text(36,166,'RADIO COMMUNICATION EXAMPLES',11,'green',True)
for i,(k,v) in enumerate(D['examples']):
    y=178+i*50;p.rect(36,y,540,44,'light');p.rect(36,y,4,44,'green');p.text(50,y+15,k,9,'green',True);p.text(50,y+31,'"'+v+'"',9.4)
p.text(36,395,'DEPARTMENTAL RADIO REGULATIONS',11,'green',True)
for i,v in enumerate(D['regulations']):
    y=415+i*19;p.rect(38,y-6,4,4,'green');p.text(50,y,v,9.5)
p.rect(36,570,540,154,'dark');p.text(50,591,'DOCUMENT CONTROL',11,'gold',True)
for i,(k,v) in enumerate(D['control']):
    y=612+i*19;p.text(50,y,k,9,'tan');p.text(181,y,v,9,'white',True)
p.text(50,706,'Custom ACRP roleplay codes; not a verified real-world police codebook.',9,'tan')
pages.append(p)
objects=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Kids [5 0 R 7 0 R 9 0 R 11 0 R] /Count 4 >>',b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>',b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>']
for p in pages:
    stream=p.stream(); streamid=len(objects)+2
    objects.append(f'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 3 0 R /F2 4 0 R >> >> /Contents {streamid} 0 R >>'.encode())
    objects.append(f'<< /Length {len(stream)} >>\nstream\n'.encode()+stream+b'endstream')
pdf=b'%PDF-1.4\n';offsets=[0]
for i,o in enumerate(objects,1):
    offsets.append(len(pdf));pdf+=f'{i} 0 obj\n'.encode()+o+b'\nendobj\n'
xref=len(pdf);pdf+=f'xref\n0 {len(offsets)}\n0000000000 65535 f \n'.encode()
pdf+=b''.join(f'{o:010d} 00000 n \n'.encode() for o in offsets[1:])
pdf+=f'trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n'.encode()
out=Path('policy/MDPD-Radio-SOP.pdf');out.write_bytes(pdf)
