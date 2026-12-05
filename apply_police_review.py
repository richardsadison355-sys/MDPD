from pathlib import Path
def rep(s,a,b):
    if s.count(a)!=1: raise RuntimeError('Report review source mismatch: '+a[:100])
    return s.replace(a,b,1)
p=Path('app.py');s=p.read_text()
s=rep(s,'import police_reports','import police_reports\nimport police_review')
s=rep(s,"        if 'deleted' not in", "        police_review.migrate(c)\n        if 'deleted' not in")
s=rep(s,"            out['police_reports']=police_reports.list_reports(c,u,rows)","            out['police_reports']=[r for r in police_reports.list_reports(c,u,rows) if r['kind']!='supervisor' or police_reports.supervisor_allowed(u,ROLE_LEVELS)]\n        out['police_review_access']=police_review.allowed(u,ROLE_LEVELS)\n        if out['police_review_access']: out['police_review_queue']=police_review.queue(c,rows)")
s=rep(s,"            return police_reports.read(c,u,d,ROLE_LEVELS,require,one,integer)",'''            return police_review.read(c,u,d,ROLE_LEVELS,require,one,rows,integer)
        if a=='police-report-review':
            return police_review.review(c,u,d,ROLE_LEVELS,require,one,integer,audit,now,send)
        if a=='police-report-resubmit':
            return police_review.resubmit(c,u,d,ROLE_LEVELS,require,one,integer,audit,now)''')
p.write_text(s)
p=Path('police_reports.py');s=p.read_text()
s=rep(s,"SELECT id,kind,author_id,author_name,author_rank,author_callsign,created FROM police_reports","SELECT id,kind,author_id,author_name,author_rank,author_callsign,created,review_status,review_version FROM police_reports")
p.write_text(s)
p=Path('static/app.js');s=p.read_text()
s=rep(s,"['Administration','Disciplinary Management','Access Requests',","['Administration','Disciplinary Management',...(S.police_review_access?['Report Review']:[]),'Access Requests',")
s=rep(s,"case 'Reports':return policeReportView();","case 'Reports':return policeReportView();\ncase 'Report Review':return S.police_review_access?policeReviewView():empty('Access restricted.');")
s=rep(s,"case 'police-report-open':await openPoliceReport(id);return;","case 'police-report-open':await openPoliceReport(id);return;\ncase 'police-review-open':await openPoliceReview(id);return;\ncase 'police-report-correct':await openPoliceCorrection(id);return;")
s=rep(s,"function policeFormFields(kind){","function policeFormFields(kind,values={}){")
s=rep(s,"const identity=(S.user.display_name||S.user.fivem)+' / '+S.user.rank+' / '+S.user.callsign;","const identity=(S.user.display_name||S.user.fivem)+' / '+S.user.rank+' / '+S.user.callsign; const value=values[key]??'';")
s=rep(s,"esc(v)+'\">'+esc(v)+'</option>'","esc(v)+'\" '+(v===value?'selected':'')+'>'+esc(v)+'</option>'")
s=rep(s,"return area(key,title,'', (opt?","return area(key,title,value, (opt?")
s=rep(s,"return field(key,title,'',inputType,","return field(key,title,value,inputType,")
s=rep(s,"+btn('View report','police-report-open',r.id)","+'<div class=\"actions\">'+tag(r.review_status||'Pending Review')+btn('View report','police-report-open',r.id)+(r.review_status==='Corrections Required'&&Number(r.author_id)===Number(S.user.id)?btn('Correct & resubmit','police-report-correct',r.id):'')+'</div>'")
s=rep(s,"+sections+'<p class=\"muted\">Fictional roleplay report.","+tag(r.review_status)+policeReviewHistory(r)+sections+(r.review_status==='Corrections Required'&&Number(r.author_id)===Number(S.user.id)?btn('Correct & resubmit','police-report-correct',r.id,'primary'):'')+'<p class=\"muted\">Fictional roleplay report.")
s+= '\n'+Path('police_review_ui.js').read_text()
p.write_text(s)
p=Path('static/index.html');s=p.read_text();s=rep(s,'src="/app.js?v=police-reports-1"','src="/app.js?v=police-review-1"');p.write_text(s)
p=Path('static/style.css');p.write_text(p.read_text()+'''
.review-note{border-left:3px solid #a16207;padding:10px 12px;margin:8px 0;background:#fff8e7;color:#462b08;overflow-wrap:anywhere}.review-note p{white-space:pre-wrap;margin:4px 0}.review-field{margin:10px 0}.review-field textarea{min-height:70px}.review-list [hidden]{display:none!important}.review-history{margin:12px 0}.review-history details{margin:8px 0}.review-history summary{cursor:pointer}.review-status{margin:8px 0}
''')
