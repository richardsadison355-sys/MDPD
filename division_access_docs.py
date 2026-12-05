from io import BytesIO
from xml.sax.saxutils import escape
from reportlab.lib.colors import HexColor,white
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.platypus import SimpleDocTemplate,Paragraph
DOCUMENTS={'division-sop':'Divisional Standard Operating Procedures','rank-structure':'Divisional Rank Structure & Command'}
POLICIES={
'k9':('K9 roleplay and handler coordination','Maintain handler certification and use only approved roleplay assets. Coordinate animal-related scenes with other players and respect server rules. Record assignments, training and simulated deployments.'),
'air-marine':('Air and marine roleplay','Use approved aircraft and vessels within your certification. Coordinate dispatch, staffing and scene permissions. Follow server flight and boating rules. Record simulated missions and asset usage.'),
'swat':('Specialized team roleplay','Participation requires division approval and current roleplay certification. Command approves specialized scenes and coordinates with server staff. Respect server rules and document participation.'),
'traffic':('Traffic services roleplay','Use authorized traffic vehicles and markings. Document traffic-related roleplay, maintain professional communications, respect server scene rules and escalate concerns to a supervisor.'),
'fto':('Field training and evaluation','Use department-approved training modules and evaluation forms. Document attendance, observations and corrective coaching. Only authorized instructors may certify training; refer disputes to command.')}
EXTRA={"k9":[["Handler qualification","Complete approved handler orientation, supervised scenarios and documented evaluation before certification."],["Animal welfare","Respect roleplay consent, avoid disruptive scenes and report asset issues to leadership."]],"air-marine":[["Crew qualification","Complete aircraft or vessel familiarization and supervised roleplay evaluation before independent assignments."],["Mission records","Record crew, asset, assignment and outcome; report simulated equipment issues."]],"swat":[["Membership and readiness","Complete division orientation and approved team exercises. Obtain command approval for specialized roleplay events."],["Scene review","Document participating members, authorizations and outcomes; conduct a supervisor-led review."]],"traffic":[["Traffic assignments","Follow server traffic rules and approved vehicle restrictions. Coordinate assignments with supervisors."],["Documentation","Record incident references, involved units and disposition; submit reports for review."]],"fto":[["Training workflow","Record trainee attendance, module completion, observed performance and coaching."],["Certification","Use approved evaluation criteria. Refer disputed results to command and document final certification."]]}
RANKS=[('Department oversight','Captain and above','Policy approval, appointments and removal decisions.'),('Division Commander','Command-appointed','Leads the division and supervises activity.'),('Assistant Division Commander','Command-appointed','Supports division leadership and coverage.'),('Division Supervisor','Command-appointed','Monitors standards, reports and training.'),('Certified Division Member','Approved member','Performs authorized roleplay duties.'),('Division Trainee','Pending certification','Participates in supervised training only.')]
def make_pdf(key,name,kind):
    buf=BytesIO()
    green=HexColor('#103b2b');gold=HexColor('#d4af52');ink=HexColor('#23382d')
    styles=getSampleStyleSheet()
    styles.add(ParagraphStyle(name='DTitle',fontName='Helvetica-Bold',fontSize=23,leading=27,textColor=green,spaceAfter=14))
    styles.add(ParagraphStyle(name='DHeading',fontName='Helvetica-Bold',fontSize=13,leading=17,textColor=green,spaceBefore=11,spaceAfter=6))
    styles.add(ParagraphStyle(name='DBody',fontName='Helvetica',fontSize=10,leading=15,textColor=ink,spaceAfter=7))
    doc=SimpleDocTemplate(buf,pagesize=(612,792),leftMargin=48,rightMargin=48,topMargin=100,bottomMargin=65,title=name+' - '+DOCUMENTS[kind])
    story=[]
    def add(s,style='DBody'):story.append(Paragraph(escape(s),styles[style]))
    add(name,'DTitle');add(DOCUMENTS[kind],'DHeading')
    if kind=='division-sop':
        add('Roleplay reference / Draft for Command Staff approval.')
        sections=[('01 Scope and eligibility','Assigned Discord division role or Captain+ clearance is required. Complete required training before independent division duties.'),('02 Division responsibilities',POLICIES[key][0]+'. '+POLICIES[key][1]),('03 Professional conduct','Follow ACRP rules, department policy, supervisor directions and respectful communication standards.'),('04 Documentation and training','Complete required reports and training records. Use approved vehicles, uniforms and equipment.'),('05 Discipline and review','Active disciplinary strikes may result in review of division membership. Command determines removal or reinstatement. A strike does not automatically remove a member.'),('06 Command and escalation','Refer grievances, access requests and certification decisions to division leadership or Department Command.')]
        for title,body in sections+EXTRA[key]:add(title,'DHeading');add(body)
    else:
        add('Proposed division position hierarchy. Individual appointments require Command Staff approval. Named incumbents have not been verified.')
        for title,eligibility,desc in RANKS:add(title+' / '+eligibility,'DHeading');add(desc)
    def chrome(page,doc):
        page.setFillColor(green);page.rect(0,710,612,82,fill=1,stroke=0)
        page.setFillColor(gold);page.rect(48,722,65,3,fill=1,stroke=0)
        page.setFont('Helvetica-Bold',10);page.drawString(48,769,'ATLANTIC COAST RP / OFFICE OF COMMAND STAFF')
        page.setFillColor(white);page.setFont('Helvetica-Bold',17);page.drawString(48,742,'MIAMI-DADE POLICE DEPARTMENT')
        page.setFillColor(ink);page.setFont('Helvetica',9);page.drawString(48,38,'ACRP / ROLEPLAY ONLY');page.drawRightString(564,38,'PAGE '+str(doc.page))
    doc.build(story,onFirstPage=chrome,onLaterPages=chrome)
    return buf.getvalue()
