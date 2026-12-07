from pathlib import Path
import re
p=Path('static/app.js');p.write_text(p.read_text()+'\n'+Path('mdpd_landing.js').read_text())
p=Path('static/style.css');p.write_text(p.read_text()+'\n'+Path('mdpd_landing.css').read_text())
p=Path('static/index.html');s=p.read_text();s=re.sub(r'/app\.js\?v=[^"\x27 ]+','/app.js?v=contact-home-73',s);s=re.sub(r'/style\.css\?v=[^"\x27 ]+','/style.css?v=contact-home-73',s);p.write_text(s)

# Bundle the uploaded artwork at its original aspect ratio and provide a public image route.
from PIL import Image
from shutil import copyfile
asset=Path('mdpd-homepage-banner.jpg')
with Image.open(asset) as im:
    assert im.size==(2048,682) and im.format=='JPEG','Unexpected homepage banner dimensions'
    im.verify()
copyfile(asset,Path('static/mdpd-homepage-banner.jpg'))
badge=Path('mdpd-reference-badge.webp')
with Image.open(badge) as im:
    assert im.format=='WEBP' and im.size==(85,106),'Reference badge dimensions invalid'
    im.verify()
copyfile(badge,Path('static/mdpd-reference-badge.webp'))
p=Path('app.py');s=p.read_text()
anchor="        if website_release_notice.marker(self,method,path): return"
assert s.count(anchor)==1
s=s.replace(anchor,'''        if method=='GET' and path=='/mdpd-reference-badge.webp':
            raw=(ROOT/'static'/'mdpd-reference-badge.webp').read_bytes()
            self.send_response(200); self.send_header('Content-Type','image/webp'); self.send_header('Content-Length',str(len(raw))); self.send_header('Cache-Control','public, max-age=3600'); self.send_header('X-Content-Type-Options','nosniff'); self.end_headers(); self.wfile.write(raw); return
        if method=='GET' and path=='/mdpd-homepage-banner.jpg':
            raw=(ROOT/'static'/'mdpd-homepage-banner.jpg').read_bytes()
            self.send_response(200); self.send_header('Content-Type','image/jpeg'); self.send_header('Content-Length',str(len(raw))); self.send_header('Cache-Control','public, max-age=3600'); self.send_header('X-Content-Type-Options','nosniff'); self.end_headers(); self.wfile.write(raw); return
'''+anchor)
p.write_text(s)
print('Uploaded MDPD homepage banner verified and bundled; legacy community banner omitted from homepage.',flush=True)
