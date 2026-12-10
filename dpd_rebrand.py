from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import math,re,json
root=Path('static')
def font(n):
    try:return ImageFont.truetype('DejaVuSans-Bold.ttf',n)
    except OSError:return ImageFont.load_default(size=n)
navy='#102747';gold='#d5b46b';white='#ffffff'
badge=Image.new('RGBA',(600,600));d=ImageDraw.Draw(badge)
d.polygon([(60,65),(300,20),(540,65),(520,350),(450,470),(300,580),(150,470),(80,350)],fill=gold)
d.polygon([(80,82),(300,42),(520,82),(500,345),(435,455),(300,552),(165,455),(100,345)],fill=navy)
for y,t,n in [(120,'DALLAS',64),(195,'POLICE',52),(455,'ROLEPLAY',34)]:
    d.text((300,y),t,font=font(n),fill=white,anchor='mm')
pts=[(300+ (112 if i%2==0 else 47)*math.cos(-math.pi/2+i*math.pi/5),320+(112 if i%2==0 else 47)*math.sin(-math.pi/2+i*math.pi/5)) for i in range(10)]
d.polygon(pts,fill=gold)
banner=Image.new('RGB',(2048,682),navy);b=ImageDraw.Draw(banner)
for i in range(0,2048,160):
    h=80+(i*17)%240;b.rectangle((i,682-h,i+110,682),fill='#1c385b')
b.line((0,640,2048,640),fill=gold,width=8)
banner.paste(badge.resize((480,480)),(1450,90),badge.resize((480,480)))
for p in root.rglob('*'):
    if not p.is_file():continue
    if p.suffix.lower() in ('.png','.jpg','.jpeg','.webp','.ico') and re.search(r'logo|badge|seal|brand|banner|favicon|icon|mdpd',p.stem,re.I):
        try:
            with Image.open(p) as old: size=old.size
            if min(size)<1:continue
            if 'banner' in p.stem.lower() or size[0]>size[1]*2: im=banner.resize(size)
            else:
                im=Image.new('RGBA',size,navy);mark=badge.copy();mark.thumbnail(size);im.alpha_composite(mark,((size[0]-mark.width)//2,(size[1]-mark.height)//2))
            if p.suffix.lower() in ('.jpg','.jpeg','.ico'):im=im.convert('RGB')
            im.save(p)
        except (OSError,ValueError):raise
badge.save(root/'mdpd-official-logo.png')
banner.save(root/'mdpd-homepage-banner.jpg')
def rename(s):
    for a,b in [('MIAMI-DADE<br>','DALLAS<br>'),('MIAMI-DADE POLICE DEPARTMENT','DALLAS POLICE DEPARTMENT'),('Miami-Dade Police Department','Dallas Police Department'),('Miami-Dade','Dallas'),('MIAMI-DADE','DALLAS'),('Miami Dade','Dallas'),('Miami-Dade County','Dallas'),('MDPD','DPD')]:
        if a=='MDPD':
            s=re.sub(r'(?<![A-Za-z0-9_])MDPD(?![A-Za-z0-9_])',b,s)
        else:s=s.replace(a,b)
    return s
for p in root.rglob('*'):
    if p.is_file() and p.suffix in ('.js','.html','.webmanifest','.css'):
        s=p.read_text();s=rename(s)
        if p.name=='index.html':s=re.sub(r'(/(?:app.js|style.css)\\?v=)[^"\x27 ]+',r'\g<1>dpd-20261210',s)
        p.write_text(s)
for p in Path('.').glob('*.py'):
    if p.name.startswith(('apply_','test_')) or p.name in ('dpd_rebrand.py','discord_auth.py','mdpd_discord.py'):continue
    s=p.read_text()
    # Keep legacy role identifiers, environment variables and internal database keys.
    for a,b in [('MIAMI-DADE POLICE DEPARTMENT','DALLAS POLICE DEPARTMENT'),('Miami-Dade Police Department','Dallas Police Department'),('MIAMI-DADE','DALLAS'),('Miami-Dade','Dallas')]:s=s.replace(a,b)
    p.write_text(s)
print('Dallas roleplay artwork and portal branding installed',flush=True)
