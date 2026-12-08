import police_report_pdf as p
import police_reports as pr
for kind in pr.TEMPLATES:
    r={'id':1,'kind':kind,'created':'2026-12-05','author_name':'Test Officer','author_rank':'LT','author_callsign':'1L-01','fields':{f[0]:'Example record' for _,fs in pr.TEMPLATES[kind][1] for f in fs}}
    assert p.build(r).startswith(b'%PDF-')
print('All eleven police report PDF layouts passed.')
