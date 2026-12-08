"""Structured, fictional roleplay report templates and account-linked persistence."""
from datetime import date, datetime
import json

TEMPLATES=json.loads("{\"arrest\":[\"MDPD ARREST REPORT\",[[\"Location and time\",[[\"postal\",\"POSTAL\"],[\"street\",\"STREET\"],[\"date\",\"DATE\",\"date\"],[\"time\",\"TIME\",\"time\"]]],[\"Arrest details\",[[\"reason\",\"REASONING FOR ARREST\",\"area\"],[\"facts\",\"ARREST FACTS\",\"area\"],[\"person_items\",\"FOUND ON SUSPECT\",\"area\"],[\"vehicle_items\",\"FOUND IN VEHICLE\",\"area\"],[\"drug_results\",\"DRUG TESTS RESULTS\",\"area\"]]],[\"Personnel and suspects\",[[\"suspects\",\"Suspects Names\"],[\"officers\",\"Officers Involved\"]]]]],\"ois\":[\"MDPD Officer-Involved Shooting (OIS) Narrative Report\",[[\"Incident information\",[[\"date\",\"Date\",\"date\"],[\"time\",\"Time\",\"time\"],[\"location\",\"Location\"],[\"weapons\",\"Weapons Used\"],[\"bodycam\",\"Has Body-Cam Footage\",\"yn\"]]],[\"Narrative\",[[\"narrative\",\"Narrative\",\"area\"]]]]],\"citation\":[\"MDPD Citation Report\",[[\"Location and time\",[[\"postal\",\"POSTAL\"],[\"street\",\"STREET\"],[\"date\",\"Date\",\"date\"],[\"time\",\"Time\",\"time\"]]],[\"Citation details\",[[\"facts\",\"Incident Facts\",\"area\"],[\"offense\",\"Citation Offense\"],[\"suspects\",\"Suspects Names\"],[\"officers\",\"Officers Involved\"]]]]],\"swat\":[\"MDPD SWAT Activation Report\",[[\"1. Incident Overview\",[[\"datetime\",\"Date/Time\",\"datetime-local\"],[\"location\",\"Location\"],[\"incident_type\",\"Incident Type\"],[\"requesting_unit\",\"Requesting Unit (Name/Rank)\"]]],[\"2. SWAT Team Details\",[[\"leader\",\"Team Leader/Scene Command (Name/Rank)\"],[\"members\",\"Members (Names/Ranks)\",\"area\"],[\"special_units\",\"Special Units\"]]],[\"3. Actions Taken\",[[\"summary\",\"Summary\",\"area\"],[\"outcome\",\"Outcome\",\"area\"]]],[\"4. Submission\",[[\"submitted_by\",\"Submitted By (Name/Rank)\",\"sign\"],[\"approved_by\",\"Approved and Signed Off By (Name/Rank)\",\"optional\"]]]]],\"incident\":[\"MDPD Incident Report\",[[\"Incident Information\",[[\"datetime\",\"Date & Time\",\"datetime-local\"],[\"units\",\"Units Involved\"],[\"incident\",\"Incident\"],[\"location\",\"Location\"],[\"report\",\"Report\",\"area\"],[\"signed\",\"Signed\",\"sign\"]]]]],\"air\":[\"MDPD AIR ONE REPORT\",[[\"Unit Information\",[[\"pilot\",\"Pilot (Name/Callsign)\"],[\"copilot\",\"Co-Pilot (Name/Callsign)\",\"optional\"]]],[\"Pre-Flight Information\",[[\"instrument\",\"Instrument Check (Outcome)\"],[\"duration\",\"Estimated Flight Duration\"],[\"departure\",\"Flight Departing (Location/Time)\"]]],[\"Flight Information\",[[\"jurisdictions\",\"Pursuit Entered Multiple Jurisdictions\",\"yn\"],[\"departments\",\"Departments Alerted of Pursuit\",\"optional\"]]],[\"Narrative\",[[\"narrative\",\"Narrative\",\"area\"]]],[\"Administrative\",[[\"assisting\",\"Assisting Officers\",\"optional\"],[\"signing\",\"Signing Officer\",\"sign\"]]]]],\"pursuit\":[\"MDPD PURSUIT REPORT\",[[\"Person(s) Information\",[[\"primary\",\"Primary Unit\"],[\"secondary\",\"Secondary Unit\",\"optional\"],[\"offender\",\"Offender Name\"],[\"vehicle\",\"Offender Vehicle Description\"]]],[\"Pursuit Information\",[[\"information\",\"Pursuit Information\",\"area\"],[\"tactics\",\"Tactics Used\",\"area\"],[\"deployments\",\"Number of Tactic Deployments\",\"number\"],[\"speed\",\"Speed Unit Deployed\",\"optional\"],[\"pit\",\"Supervisor Approval for PIT\",\"yna\"],[\"supervisor\",\"Supervisor Name\",\"optional\"],[\"jurisdictions\",\"Pursuit Entered Multiple Jurisdictions\",\"yn\"],[\"departments\",\"Departments Alerted of Pursuit\",\"optional\"]]],[\"HEAT\",[[\"oncoming\",\"Oncoming Lane Used\",\"yna\"],[\"conditions\",\"Oncoming Lane Conditions\",\"optional\"],[\"reason_used\",\"Reason Used\",\"optional\"]]],[\"Outcome\",[[\"outcome\",\"Outcome\",\"area\"]]],[\"Final Stop Information\",[[\"postal\",\"Postal\"],[\"address\",\"Address\"],[\"date\",\"Date\",\"date\"]]],[\"Administrative\",[[\"assisting\",\"Assisting Officers\",\"optional\"],[\"signing\",\"Signing Officer\",\"sign\"],[\"approved_by\",\"Approved By (HEAT TL+)\",\"optional\"]]]]],\"k9\":[\"MDPD K9 Incident Report\",[[\"Incident Information\",[[\"datetime\",\"Date/Time\",\"datetime-local\"],[\"postal\",\"Postal\"],[\"street\",\"Street\"]]],[\"Canine Deployment Information\",[[\"deployment\",\"Deployment Type\",[\"Apprehension\",\"Narcotics\",\"Search\",\"Other\"]],[\"results\",\"Deployment Results\",[\"Success\",\"Partial\",\"Unsuccessful\"]],[\"narrative\",\"Narrative\",\"area\"]]],[\"Handler / K9 Team Info\",[[\"handler\",\"Handler Name / Callsign\"],[\"k9\",\"K9 Name\"]]],[\"Suspect Information (roleplay character only)\",[[\"suspect\",\"Suspect Name\",\"optional\"],[\"dob\",\"Date of Birth\",\"optional-date\"],[\"person_items\",\"Items Found On Person\",\"optional-area\"],[\"vehicle_items\",\"Items Found In Vehicle\",\"optional-area\"]]],[\"Canine Bite / Use of Force Information (if applicable)\",[[\"bite_accidental\",\"Was Bite Accidental?\",\"yna\"],[\"warnings\",\"Were Warnings Given Prior to Bite?\",\"yna\"],[\"supervisor\",\"Supervisor Notified (Name/Callsign)\",\"optional\"],[\"force\",\"Force Used\",[\"Not applicable\",\"Bite\",\"Other\"]],[\"outcome\",\"Outcome\",\"optional-area\"],[\"force_narrative\",\"Narrative\",\"optional-area\"]]],[\"Medical Information\",[[\"suspect_injuries\",\"Injuries to Suspect\",\"yna\"],[\"injury_details\",\"Suspect Injury Details\",\"optional-area\"],[\"treatment\",\"Medical Treatment Needed\",\"yna\"],[\"released\",\"Treated On Scene and Released to LE\",\"yna\"],[\"ambulance\",\"Transported by Ambulance\",\"yna\"],[\"hospital\",\"If Transported, Hospital Name\",\"optional\"]]],[\"Handler / K9 Status\",[[\"handler_injuries\",\"Injuries to Handler\",\"yn\"],[\"handler_details\",\"Handler Injury Details\",\"optional-area\"],[\"k9_injuries\",\"Injuries to K9\",\"yn\"],[\"k9_details\",\"K9 Injury Details\",\"optional-area\"],[\"medical\",\"Medical Treatment Received (details)\",\"optional-area\"]]]]],\"traffic\":[\"MDPD Traffic Stop Report\",[[\"Location and time\",[[\"postal\",\"POSTAL\"],[\"street\",\"STREET\"],[\"date\",\"Date\",\"date\"],[\"time\",\"Time\",\"time\"]]],[\"Driver and Vehicle\",[[\"driver\",\"Driver Name\"],[\"vehicle\",\"Vehicle Description\"],[\"plate\",\"License Plate\",\"optional\"]]],[\"Stop Details\",[[\"reason\",\"Reason for Stop\"],[\"facts\",\"Incident Facts / Narrative\",\"area\"],[\"outcome\",\"Disposition\",[\"Verbal Warning\",\"Written Warning\",\"Citation\",\"Arrest\",\"Other\"]],[\"offense\",\"Offense / Citation Details\",\"optional-area\"],[\"officers\",\"Officers Involved\"],[\"signing\",\"Signing Officer\",\"sign\"]]]]]}")
TEMPLATES['supervisor']=["MDPD SUPERVISORY REPORT",[["Incident information",[["datetime","Incident date and time","datetime-local"],["location","Incident location"],["incident","Incident type"],["officers","Involved officers (names, ranks and callsigns)","area"]]],["Command decisions",[["decisions","Command decisions and authorizations","area"],["rationale","Reasoning and policy references","area"],["outcome","Outcome and follow-up","area"]]],["Report information",[["report","Supervisory narrative","area"],["cad_reference","Pulse CAD report ID or reference","optional"],["cad_summary","CAD report information (manually entered, not verified import)","optional-area"]]],["Supervisor certification",[["signing","Signing supervisor","sign"],["supervisor_rank","Rank of supervisor","sign-rank"]]]]]
TEMPLATES['shift']=["MDPD SHIFT REPORT",[["Officer identification",[["officer_name","Officer's name","sign-name"],["badge_number","Badge number"]]],["Shift information",[["date","Shift date","date"],["time","Time clock in","time"],["timezone","Time zone",["Eastern (ET)","Central (CT)","Mountain (MT)","Pacific (PT)","Alaska (AKT)","Hawaii (HT)","UTC","Other"]],["clock_out","Time clock out","time"]]],["Shift narrative",[["narrative","Detailed shift narrative","area"]]],["Officer certification",[["signed","Signed by submitting officer","sign"]]]]]
def supervisor_allowed(u,levels):
    return u.get('rank') in ('LT','Captain','Police Commander','Deputy Chief','Assistant Chief of Police','Chief') and u.get('level',-1)>=levels.get('LT',4) and levels.get(u['rank'],-1)>=levels.get('LT',4)
def auto_approval_allowed(u,levels):
    threshold=levels.get('Captain',5)
    return supervisor_allowed(u,levels) and u['level']>=threshold and levels.get(u['rank'],-1)>=threshold
CHOICES={'yn':['Y','N'],'yna':['Y','N','N/A']}
def allowed(u,role_levels):
    return u['level']>=2 and role_levels.get(u['rank'],-1)>=2
def require_access(u,role_levels,require):
    require(allowed(u,role_levels),'Police Officer rank or higher is required.',403)
def validate(kind,form,u,require):
    require(kind in TEMPLATES,'Invalid report type.',400)
    require(isinstance(form,dict),'Invalid report fields.',400)
    clean={}
    identity=(u.get('display_name') or u['fivem'])+' / '+u['rank']+' / '+u['callsign']
    for _, fields in TEMPLATES[kind][1]:
        for f in fields:
            key,label=f[:2]; t=f[2] if len(f)>2 else 'text'
            if t=='sign-name':
                clean[key]=u.get('display_name') or u['fivem']; continue
            if t=='sign-rank':
                clean[key]=u['rank']; continue
            if t=='sign':
                clean[key]=identity; continue
            v=form.get(key,'')
            require(isinstance(v,str),'Invalid '+label,400); v=v.strip()
            optional=isinstance(t,str) and t.startswith('optional')
            require(bool(v) or optional,'Complete '+label,400)
            limit=6000 if t in ('area','optional-area') else 300
            require(len(v)<=limit,label+' is too long.',400)
            choices=t if isinstance(t,list) else CHOICES.get(t)
            if choices is not None: require(v in choices,'Invalid '+label,400)
            if v and t in ('date','optional-date','datetime-local','time','number'):
                try:
                    if t in ('date','optional-date'): date.fromisoformat(v)
                    elif t=='datetime-local': datetime.fromisoformat(v)
                    elif t=='time': datetime.strptime(v,'%H:%M')
                    else: require(v.isascii() and v.isdigit() and len(v)<=6,'Invalid '+label,400)
                except ValueError: require(False,'Invalid '+label,400)
            clean[key]=v
    return clean
def list_reports(c,u,rows):
    sql='SELECT id,kind,author_id,author_name,author_rank,author_callsign,created FROM police_reports'
    return rows(c,sql+('' if u['level']>=6 else ' WHERE author_id=?')+' ORDER BY id DESC',() if u['level']>=6 else (u['id'],))
def create(c,u,d,role_levels,require,audit,now):
    require_access(u,role_levels,require)
    kind=d.get('report_kind','')
    require(isinstance(kind,str),'Invalid report type.',400)
    if kind=='supervisor':require(supervisor_allowed(u,role_levels),'Lieutenant or higher is required for supervisory reports.',403)
    if kind=='shift':require(d.get('shift_certify')=='yes','Confirm your electronic officer signature.',400)
    fields=validate(kind,d,u,require)
    rid=c.execute('INSERT INTO police_reports(kind,author_id,author_name,author_rank,author_callsign,fields,created) VALUES(?,?,?,?,?,?,?)',(kind,u['id'],u.get('display_name') or u['fivem'],u['rank'],u['callsign'],json.dumps(fields,ensure_ascii=False),now())).lastrowid
    audit(c,u,'Police report submitted','RP-'+str(rid)+' / '+kind)
    approved=kind!='shift' and auto_approval_allowed(u,role_levels)
    if approved:
        identity=(u.get('display_name') or u['fivem'])+' / '+u['rank']+' / '+u['callsign']
        c.execute("UPDATE police_reports SET review_status='Approved',review_version=1 WHERE id=?",(rid,))
        c.execute('INSERT INTO police_report_reviews(report_id,version,action,actor_id,actor_name,note,corrections,snapshot,created) VALUES(?,?,?,?,?,?,?,?,?)',(rid,1,'Auto-approved by rank',u['id'],identity,'Captain+ submission policy; no independent reviewer required.','{}',json.dumps(fields,ensure_ascii=False),now()))
        audit(c,u,'Police report auto-approved','RP-'+str(rid)+' / '+u['rank'])
    return {'report_number':'RP-'+str(rid),'review_status':'Approved' if approved else 'Pending Review'}
def read(c,u,d,role_levels,require,one,integer):
    require_access(u,role_levels,require)
    r=one(c,'SELECT * FROM police_reports WHERE id=?',(integer(d,'id'),))
    require(r and (r['author_id']==u['id'] or u['level']>=6),'Report not found or access restricted.',404)
    require(r['kind']!='supervisor' or supervisor_allowed(u,role_levels),'Report not found or access restricted.',404)
    r['fields']=json.loads(r['fields'])
    return r
