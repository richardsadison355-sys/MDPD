from io import BytesIO
from xml.sax.saxutils import escape
from reportlab.platypus import SimpleDocTemplate,Paragraph,Table,TableStyle,Spacer
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.colors import HexColor,white
import police_reports as pr
import police_review
from mdpd_branding import draw_logo
def build(r):
    out=BytesIO(); title,sections=pr.TEMPLATES[r['kind']]
    ink=HexColor('#111111'); line=HexColor('#c6d7eb'); gray=HexColor('#edf3fa'); green=HexColor('#102b4d'); gold=HexColor('#477fb6')
    label=ParagraphStyle('label',fontName='Helvetica',fontSize=8,leading=10,textColor=ink)
    value=ParagraphStyle('value',fontName='Helvetica',fontSize=10,leading=14,textColor=ink,wordWrap='CJK')
    heading=ParagraphStyle('heading',fontName='Helvetica-Bold',fontSize=10,leading=13,textColor=ink)
    big=ParagraphStyle('title',fontName='Helvetica-Bold',fontSize=17,leading=21,textColor=ink)
    def para(v,s=value):return Paragraph(escape(str(v or '—')).replace('\n','<br/>'),s)
    def cell(k,v):return [para(k,label),para(v)]
    def table(rows,widths):
        t=Table(rows,colWidths=widths,hAlign='LEFT')
        t.setStyle(TableStyle([('GRID',(0,0),(-1,-1),.5,line),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5)]))
        return t
    story=[para('MDPD',heading),para(title.upper(),big),Spacer(1,8),table([[cell('Report number','RP-'+str(r['id'])),cell('Submitted',r['created']),cell('Status',r.get('review_status','Pending Review'))]],[180]*3)]
    for name,fields in sections:
        bar=Table([[para(name.upper(),heading)]],colWidths=[540]);bar.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),gray),('LINEABOVE',(0,0),(-1,0),1,line),('LINEBELOW',(0,0),(-1,0),.5,line)]));story.extend([Spacer(1,9),bar])
        pending=[]
        def flush():
            if pending:
                story.append(table([pending+[cell('','')]*(3-len(pending))],[180]*3));pending.clear()
        for key,l,*types in fields:
            t=types[0] if types else 'text';v=r['fields'].get(key,'')
            if t in ('area','optional-area'):
                flush();story.extend([para(l,label),para(v),Spacer(1,5)])
            else:
                pending.append(cell(l,v))
                if len(pending)==3:flush()
        flush()
    story.extend([Spacer(1,12),para('SIGNATURES',heading),table([[cell('Submitting officer (account verified)',r['author_name']+' / '+r['author_rank']+' / '+r['author_callsign']),cell('Approval / approving supervisor',next(((h['actor_name']+' (automatic by rank)' if h['action']=='Auto-approved by rank' else h['actor_name']) for h in r.get('review_history',[]) if h['action'] in ('Approved','Auto-approved by rank')),'Pending approval') if r.get('review_status')=='Approved' else 'Pending approval')]],[270,270])])
    if r['kind']=='shift':
        approved=next((h for h in r.get('review_history',[]) if h['action']=='Approved'),None) if r.get('review_status')=='Approved' else None
        story.extend([Spacer(1,8),para('MANDATORY END-OF-SHIFT REPORT — ELECTRONIC SIGNATURE RECORD',heading),para('Officer signature: '+str(r['fields'].get('signed',''))+' | Submitted: '+str(r['created'])),para('Captain+ supervisor signature: '+(approved['actor_name']+' | Signed: '+approved['created'] if approved else 'Pending independent Captain+ signature and approval'))])
    def footer(c,d):
        c.setFillColor(green);c.rect(0,710,612,82,fill=1,stroke=0)
        c.setFillColor(gold);c.rect(0,707,612,3,fill=1,stroke=0)
        c.setFillColor(white);c.roundRect(36,723,53,53,5,fill=1,stroke=0);draw_logo(c,40,727,45)
        c.setFillColor(white);c.setFont('Helvetica-Bold',15);c.drawString(102,751,'MIAMI-DADE POLICE DEPARTMENT')
        c.setFont('Helvetica',9);c.drawString(102,733,'ATLANTIC COAST ROLEPLAY / OFFICIAL REPORT')
        c.setFillColor(ink)
        c.setStrokeColor(line);c.line(36,40,576,40);c.setFont('Helvetica',8);c.drawString(36,28,'MDPD / ACRP ROLEPLAY RECORD');c.drawRightString(576,28,'RP-'+str(r['id'])+' | Page '+str(d.page))
    SimpleDocTemplate(out,pagesize=(612,792),leftMargin=36,rightMargin=36,topMargin=97,bottomMargin=54).build(story,onFirstPage=footer,onLaterPages=footer)
    return out.getvalue()
def serve(h,c,u,levels,path,require,one,rows,integer):
    require(u,'Sign in required.',401)
    token=path.rsplit('/',1)[-1]
    require(token.endswith('.pdf') and token[:-4].isascii() and token[:-4].isdigit() and len(token)<20,'Report not found.',404)
    r=police_review.read(c,u,{'id':int(token[:-4])},levels,require,one,rows,integer)
    data=build(r)
    h.send_response(200);h.send_header('Content-Type','application/pdf');h.send_header('Content-Disposition','inline; filename="MDPD-RP-'+str(r['id'])+'.pdf"');h.send_header('Cache-Control','private, no-store');h.send_header('Content-Length',str(len(data)));h.end_headers();h.wfile.write(data)
