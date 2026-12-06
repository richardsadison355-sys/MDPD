from pathlib import Path
import json,re
from PIL import Image
root=Path('static')
# Reuse the exact normalized logo used on the portal and departmental forms.
logo=Image.open(root/'mdpd-official-logo.png').convert('RGBA')
def icon(size,maskable=False):
    canvas=Image.new('RGBA',(size,size),'#103b2b')
    image=logo.copy()
    # Keep artwork inside the central safe area of Android adaptive icon masks.
    edge=int(size*(0.70 if maskable else 0.88))
    image.thumbnail((edge,edge),Image.Resampling.LANCZOS)
    canvas.alpha_composite(image,((size-image.width)//2,(size-image.height)//2))
    return canvas.convert('RGB')
sizes=[16,32,48,180,192,512]
for size in sizes:icon(size).save(root/f'mdpd-app-icon-{size}.png')
icon(512,True).save(root/'mdpd-app-maskable-512.png')
icon(48).save(root/'mdpd-favicon.ico',sizes=[(16,16),(32,32),(48,48)])
p=root/'manifest.webmanifest'
m=json.loads(p.read_text())
m.update(name='MDPD Personnel Portal',short_name='MDPD',theme_color='#103b2b',background_color='#092a1e',display='standalone',
    icons=[{'src':f'/mdpd-app-icon-{size}.png','sizes':f'{size}x{size}','type':'image/png','purpose':'any'} for size in (192,512)]+[{'src':'/mdpd-app-maskable-512.png','sizes':'512x512','type':'image/png','purpose':'maskable'}])
p.write_text(json.dumps(m,ensure_ascii=False))
p=root/'index.html';s=p.read_text()
# Remove old icon declarations without touching stylesheet or other links.
s=re.sub(r'<link\b[^>]*\brel\s*=\s*["\x27](?:shortcut\s+icon|icon|apple-touch-icon(?:-precomposed)?|mask-icon)["\x27][^>]*>', '', s,flags=re.I)
s=re.sub(r'<link\b[^>]*\brel\s*=\s*["\x27]manifest["\x27][^>]*>','',s,flags=re.I)
s=re.sub(r'<meta\b[^>]*\bname\s*=\s*["\x27](?:apple-mobile-web-app-title|apple-mobile-web-app-capable|apple-mobile-web-app-status-bar-style|application-name)["\x27][^>]*>','',s,flags=re.I)
tags='''<link rel="icon" type="image/png" sizes="32x32" href="/mdpd-app-icon-32.png">
<link rel="icon" type="image/png" sizes="48x48" href="/mdpd-app-icon-48.png">
<link rel="shortcut icon" href="/mdpd-favicon.ico">
<link rel="apple-touch-icon" sizes="180x180" href="/mdpd-app-icon-180.png">
<link rel="manifest" href="/manifest.webmanifest?v=mdpd-icons-53">
<meta name="application-name" content="MDPD">
<meta name="apple-mobile-web-app-title" content="MDPD">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
'''
assert '</head>' in s
p.write_text(s.replace('</head>',tags+'</head>',1))
# Also support browsers requesting the conventional /favicon.ico path.
p=Path('app.py');s=p.read_text();needle='        if website_release_notice.marker(self,method,path): return'
assert s.count(needle)==1
s=s.replace(needle,needle+"""
        if method=='GET' and path in ('/favicon.ico','/mdpd-favicon.ico','/mdpd-app-icon-16.png','/mdpd-app-icon-32.png','/mdpd-app-icon-48.png','/mdpd-app-icon-180.png','/mdpd-app-icon-192.png','/mdpd-app-icon-512.png','/mdpd-app-maskable-512.png','/manifest.webmanifest'):
            name='mdpd-favicon.ico' if path=='/favicon.ico' else path[1:]
            mime='image/x-icon' if name.endswith('.ico') else 'application/manifest+json' if name.endswith('.webmanifest') else 'image/png'
            raw=(ROOT/'static'/name).read_bytes()
            self.send_response(200); self.send_header('Content-Type',mime); self.send_header('Content-Length',str(len(raw))); self.send_header('Cache-Control','no-cache'); self.send_header('X-Content-Type-Options','nosniff'); self.end_headers(); self.wfile.write(raw); return""")
p.write_text(s)
for size in sizes:
    assert Image.open(root/f'mdpd-app-icon-{size}.png').size==(size,size)
assert Image.open(root/'mdpd-app-maskable-512.png').size==(512,512)
assert len(m['icons'])==3 and all((root/i['src'][1:]).is_file() for i in m['icons'])
print('Official logo favicon, Apple touch icon and Android install icon tests passed.',flush=True)
