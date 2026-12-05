import subprocess,tempfile
from division_access_docs import make_pdf,SOP_PAGES
for key in SOP_PAGES:
    with tempfile.NamedTemporaryFile(suffix='.pdf') as f:
        f.write(make_pdf(key,key,'division-sop'));f.flush()
        info=subprocess.check_output(['pdfinfo',f.name],text=True)
        assert any(x.split()==['Pages:','4'] for x in info.splitlines()),info
print('All five divisional SOPs contain exactly four pages.')
