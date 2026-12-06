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
import base64,io
favicon=Image.open(io.BytesIO(base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAADAAAAAwCAMAAABg3Am1AAAAYFBMVEX9++r+2FD8viPiuTrXpiPGlhe2nC+dlE2phBiYcx51ci5nXxtJXjVDTx89RBMgQB8sNg8aMBAPMBQNIw0EKhEDJxADJQ8EHAsBKBIAJxAAJRAAIw4AIQ0AHQwAFwoADwY+Yi4VAAAE8ElEQVR42lVWi4KrKAwdFalAQR6CIgL//5d7ou2d2cwUIebkASTx5+emYWL8f/QC/V2zYfj5pYEpl64/VB/6w0lWsX+QQey15BjjtsUjnifel1jOcpWSz2PD3xFzaUF8EINqeYv5OI6zQNp7rc17dWpV67r5XI5zA2TbzqaGR3/F+shHOf2atJQvrd/SrlJL9VJSq8uXCwJHjPW2Mad4Ly/npFIaamO84la35L0zWq8rN+aWiSkwcogMbKU4tVhnt1oK2ct+yzkjjlhXJbm7TpKqcGpyBWFdTmpnE6KEvxiudV0xBeWtVBeMvMWKneARXlxW2npLQ96/1+Lffr08uUrwki8rLBAnfJoLgE6lC8pgNB95fb8bAB5A4tAIlUG5c8tp/pnx2IzzV6nkAKT8+72ThXVbt63QkwJzzsSYIwGOHJvjynFuLr9C8/peVwJk/LD0mvMgl1CxDdttoTixLGzioUJ2Q7jrAUlnrDGWINXxiYlFfgA5uoVxNk6caTLwxrV7Y5CCMdhd/SYZnybcPxHiDcjWNcWmSQrutrK+bwQB5kUok5PmUk4TM80ibAIcuclRKCZ69JdW74f0Q8pc7uqCKz5qnPAN2LKbjVVm2Va/ytYbRbHW3m5SDn4KJze1pAdwbqeDT+qy2hgV6n7L+xBCumqqQRmjXRXwyN9BL3Apx13oy7tdSYMd3Zt36+p8S9hfI9Tu/A6FGZJfQL4W26rmytiAqNUdCI02WKO4qU3fSXADThjwdlbKCErkt472E7C2m6YtewmjxOL8c9I3wFlrtLL01tu2O+essdbtzXnS4RAdljGfN4ByB5mDHelBKYU5Vrb3RhNleqe3MNdK/AA2JOswqL63aRgmO9zE+2cyBfVMlj3lL0AM08Bal3hwA2EBpLI0QT2SchgXMY0oFvEGxNj4OI6DsTQuehh0x5QmiiZCjGPoCpwP4MgXrt448nsUeGO6w2tMVICwWEYWuiEAJRAslMDGZYH6kWQgYm8LYnzIzuO8d/1rIV5k145sVFBjoG/vH+Q4stnsUNc7mWrxsVAhJ/o8MpIDYDaKsdECaXHLugPAEsfULwDmVFfMQA0zAJJq0dg4t1rTDtvgALXHkwAF5YnipIMT42xnxtg841RmOI0SjnAfzn4d98EVHDSdPNJ3RWXERaL6iPzXVCYfpoGAd/7MDwAxUMqibSB1J/7C/2uYXq+JWsr0bSnw4noAOdYFu74IIRjHICe+CEgskxDE5IvCCAfrc5cK7ev8pa8+KZ7nzIm70GCvT9DIoILgKIF76yDcWrQJHdq9ujkUfUE1J8B1ok+h9Cv5JWdfyjn1su4fS4WE9LkBMwGOfJ7YBXQQF5zbte5Sdq2RP1gS258ndY0S5h8WrkQNBM2jlOpfoV3NKNxxow2m4eVRidH7TniOA2A/g2kJ0sBE6kniZVp1snPepavNvERI9AounGdqZvgZlpZuOEAAyEUq3D3V6bcj92VId4N9AAua4miBIJfO40xXWrD1OqA9yqBxDgt6OvSReIGBkfruvNdUyAbpSOiNXHDsWXjhKPCFkM6HII+Q70a97C2lhL3F7saKesy57h1tRGnc1nQSPyVswPL9FEDZa78fFr2hIO1735EL/7g4Vzv/fp8wYVz4kPchPbM9+C8zOCPYz9/vmQk3njIBNBFRQXqI3dnApo/6/wBYC4pTxBnejwAAAABJRU5ErkJggg=='))).convert('RGB')
for size in (16,32,48):favicon.resize((size,size),Image.Resampling.LANCZOS).save(root/f'mdpd-app-icon-{size}.png')
favicon.save(root/'mdpd-favicon.ico',sizes=[(16,16),(32,32),(48,48)])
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
tags='''<link rel="icon" type="image/png" sizes="32x32" href="/mdpd-app-icon-32.png?v=acrp54">
<link rel="icon" type="image/png" sizes="48x48" href="/mdpd-app-icon-48.png?v=acrp54">
<link rel="shortcut icon" href="/mdpd-favicon.ico?v=acrp54">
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
p=root/'index.html';s=p.read_text();p.write_text(s.replace('/app.js?v=discord-entry-52','/app.js?v=roster-restored-55'))
print('Official logo favicon, Apple touch icon and Android install icon tests passed.',flush=True)
