from pathlib import Path
from PIL import Image
import re,base64,io
root=Path('static')
js=(root/'app.js').read_text()
# Locate the original portal brand image rather than inventing or replacing the insignia.
sources=[]
for pattern in (r'<img\b[^>]*class=["\x27][^"\x27]*brand-image[^"\x27]*["\x27][^>]*>',r'<img\b[^>]*src=["\x27][^"\x27]*["\x27][^>]*>'):
    for tag in re.findall(pattern,js,re.I):
        m=re.search(r'\bsrc=["\x27]([^"\x27]+)["\x27]',tag,re.I)
        if m and (pattern.startswith(r'<img\b[^>]*class=') or re.search(r'logo|badge|seal|brand',m.group(1),re.I)):
            sources.append(m.group(1))
# Existing named logo files are a fallback for dynamic brand markup.
for p in sorted(root.rglob('*')):
    if p.is_file() and p.suffix.lower() in ('.png','.jpg','.jpeg','.webp') and re.search(r'logo|badge|seal|brand',p.stem,re.I) and not re.search(r'banner|header|cover|favicon|icon',p.stem,re.I):
        sources.append('/'+str(p.relative_to(root)))
for p in sorted(root.rglob('*')):
    if p.is_file() and p.suffix.lower() in ('.png','.jpg','.jpeg','.webp') and 'mdpd' in p.stem.lower() and not re.search(r'banner|header|cover',p.stem,re.I):
        sources.append('/'+str(p.relative_to(root)))
asset=None
for src in sources:
    try:
        if src.startswith('data:image/'):
            img=Image.open(io.BytesIO(base64.b64decode(src.split(',',1)[1])))
        else:
            path=root/src.split('?',1)[0].lstrip('/').removeprefix('static/')
            if not path.is_file():continue
            img=Image.open(path)
        img.load()
        if min(img.size)<32:continue
        asset=img.convert('RGBA');print('Official portal branding source:',src[:120],flush=True);break
    except (ValueError,OSError):continue
if asset is None:
    # Some archived builds contain only the app icon; use the existing icon, not a new mark.
    import json
    m=json.loads((root/'manifest.webmanifest').read_text())
    for entry in sorted(m.get('icons',[]),key=lambda x:x.get('sizes',''),reverse=True):
        try:
            p=root/entry['src'].lstrip('/')
            asset=Image.open(p).convert('RGBA');asset.load();print('Existing portal icon source:',p,flush=True);break
        except (OSError,KeyError):continue
assert asset is not None,'Could not locate existing MDPD portal logo'
asset.thumbnail((600,600))
asset.save(root/'mdpd-official-logo.png')
(root/'app.js').write_text(js+'\n'+Path('mdpd_form_branding.js').read_text())
p=root/'style.css';p.write_text(p.read_text()+'\n'+Path('mdpd_branding.css').read_text())
p=root/'index.html';s=p.read_text();s=re.sub(r'/app\.js\?v=[^"\x27 ]+','/app.js?v=mdpd-dark-green-gold-49',s);s=re.sub(r'/style\.css\?v=[^"\x27 ]+','/style.css?v=mdpd-dark-green-gold-49',s);p.write_text(s)
# Route the normalized logo explicitly so archive-specific static whitelists cannot hide it.
p=Path('app.py');s=p.read_text();needle='        if website_release_notice.marker(self,method,path): return'
assert s.count(needle)==1
s=s.replace(needle,needle+"""
        if method=='GET' and path=='/mdpd-official-logo.png':
            raw=(ROOT/'static'/'mdpd-official-logo.png').read_bytes()
            self.send_response(200); self.send_header('Content-Type','image/png'); self.send_header('Content-Length',str(len(raw))); self.send_header('Cache-Control','public, max-age=3600'); self.end_headers(); self.wfile.write(raw); return""")
p.write_text(s)
print('Unified MDPD form and theme branding applied.',flush=True)

import json
p=root/'manifest.webmanifest';m=json.loads(p.read_text());m.update(theme_color='#103b2b',background_color='#092a1e');p.write_text(json.dumps(m))
