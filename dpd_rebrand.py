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
# New fallback hero artwork, used until an owner uploads a custom banner.
b=ImageDraw.Draw(banner)
b.rectangle((0,0,2048,682),fill='#07152e')
for i in range(0,2048,110):
    h=100+(i*13)%300
    b.rectangle((i,682-h,i+85,682),fill='#142b50')
    for x in range(i+12,i+75,19):
        for y in range(690-h,650,25):
            if (x+y)%3:b.rectangle((x,y,x+6,y+9),fill='#8297b4')
b.rectangle((0,540,2048,682),fill='#08172f')
b.line((0,535,2048,535),fill='#b9c8df',width=3)
b.line((0,539,1024,539),fill='#306dff',width=5)
b.line((1024,539,2048,539),fill='#d52e43',width=5)
mark=badge.resize((440,440));banner.paste(mark,(80,55),mark)
b.text((570,115),'DALLAS',font=font(148),fill='white')
b.text((580,285),'POLICE DEPARTMENT',font=font(65),fill='#dce5f3')
b.text((585,390),'ATLANTIC COAST ROLEPLAY',font=font(37),fill='#b9c8df')
b.text((1024,610),'SERVICE  /  INTEGRITY  /  PROFESSIONALISM  /  ACCOUNTABILITY',font=font(35),fill='white',anchor='mm')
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
# Replace embedded legacy artwork as well as named static assets.
import base64,io
def embedded(m):
    kind=m.group(1).lower()
    try:
        raw=base64.b64decode(m.group(2),validate=True)
        with Image.open(io.BytesIO(raw)) as old: size=old.size
        if min(size)<12:return m.group(0)
        im=banner.resize(size) if size[0]>size[1]*2 else badge.resize(size)
        out=io.BytesIO()
        fmt={'jpeg':'JPEG','jpg':'JPEG','png':'PNG','webp':'WEBP','x-icon':'ICO'}.get(kind)
        if not fmt:return m.group(0)
        if fmt=='JPEG':im=im.convert('RGB')
        im.save(out,format=fmt)
        return 'data:image/'+kind+';base64,'+base64.b64encode(out.getvalue()).decode()
    except (ValueError,OSError):return m.group(0)
def rename(s):
    for a,b in [('MIAMI-DADE<br>','DALLAS<br>'),('MIAMI-DADE POLICE DEPARTMENT','DALLAS POLICE DEPARTMENT'),('Miami-Dade Police Department','Dallas Police Department'),('Miami-Dade','Dallas'),('MIAMI-DADE','DALLAS'),('Miami Dade','Dallas'),('Miami-Dade County','Dallas'),('MDPD','DPD')]:
        if a=='MDPD':
            s=re.sub(r'(?<![A-Za-z0-9_])MDPD(?![A-Za-z0-9_])',b,s)
        else:s=s.replace(a,b)
    return s
for p in root.rglob('*'):
    if p.is_file() and p.suffix in ('.js','.html','.webmanifest','.css'):
        s=p.read_text();s=rename(s)
        # Keep request protocol headers identical to the original backend.
        s=re.sub(r'(?i)(x-)dpd(?=-|[\x27\x22])',lambda m:m.group(1)+('MDPD' if m.group(0)[-3:].isupper() else 'mdpd'),s)
        s=re.sub(r'data:image/(png|jpeg|jpg|webp|x-icon);base64,([A-Za-z0-9+/=]{100,})',embedded,s)
        s=re.sub(r'(/mdpd-[A-Za-z0-9_-]+\\.(?:png|jpg|webp|ico))(?:\\?v=[A-Za-z0-9_-]+)?',r'\g<1>?v=dpd2',s)
        if p.name=='index.html':s=re.sub(r'(/(?:app.js|style.css)\\?v=)[^"\x27 ]+',r'\g<1>dpd-20261210h',s)
        p.write_text(s)
for p in Path('.').glob('*.py'):
    if p.name.startswith(('apply_','test_')) or p.name in ('dpd_rebrand.py','discord_auth.py','mdpd_discord.py'):continue
    s=p.read_text()
    # Keep legacy role identifiers, environment variables and internal database keys.
    for a,b in [('MIAMI-DADE POLICE DEPARTMENT','DALLAS POLICE DEPARTMENT'),('Miami-Dade Police Department','Dallas Police Department'),('MIAMI-DADE','DALLAS'),('Miami-Dade','Dallas')]:s=s.replace(a,b)
    p.write_text(s)
print('Dallas roleplay artwork and portal branding installed',flush=True)

# Capture sign-out before other dashboard handlers; use the existing authenticated logout API.
appjs=root/'app.js'
with appjs.open('a') as f:
    f.write(r"""
document.addEventListener('click',async function(e){
 const b=e.target?.closest?.('[data-action="logout"],[data-action="signout"],[data-action="sign-out"],button,a');
 if(!b||(!['logout','signout','sign-out'].includes(b.dataset.action)&&!/^\s*(sign out|log out|logout)\s*$/i.test(b.textContent||'')))return;
 e.preventDefault();e.stopImmediatePropagation();
 if(b.dataset.dpdSigningOut)return;
 b.dataset.dpdSigningOut='1';
 try{
   await api('logout',{});
   location.replace('/');
 }catch(err){
   delete b.dataset.dpdSigningOut;
   alert('Sign out could not be completed. Please try again. '+(err?.message||''));
 }
},true);
""")

# Owner-only branding upload through the existing authenticated mutation pipeline.
p=Path('app.py');src=p.read_text()
anchor="        if a=='profile-avatar':"
assert src.count(anchor)==1
src=src.replace(anchor,'''        if a=='branding-upload':
            require(u and u.get('level')==7,'Owner access required.',403)
            import base64,io,os
            from PIL import Image,ImageOps
            from pathlib import Path
            kind=d.get('kind')
            require(kind in ('banner','badge'),'Invalid artwork type.',400)
            try:
                raw=base64.b64decode(d.get('image',''),validate=True)
                if len(raw)>1800000:raise ValueError()
                with Image.open(io.BytesIO(raw)) as im:
                    if im.format not in ('JPEG','PNG','WEBP') or im.width*im.height>16000000:raise ValueError()
                    im=ImageOps.exif_transpose(im).convert('RGBA')
                if kind=='banner':
                    im.thumbnail((2048,1000))
                    assets={'mdpd-homepage-banner.jpg':im.convert('RGB')}
                else:
                    im.thumbnail((600,600))
                    assets={'mdpd-official-logo.png':im,'mdpd-reference-badge.webp':im}
                    for f in (ROOT/'static').glob('mdpd-app-*.png'):
                        with Image.open(f) as old: size=old.size
                        assets[f.name]=ImageOps.contain(im,size)
                folder=Path('/data/branding');folder.mkdir(parents=True,exist_ok=True)
                for name,img in assets.items():
                    fmt={'jpg':'JPEG','png':'PNG','webp':'WEBP'}[name.rsplit('.',1)[1]]
                    temp=folder/(name+'.tmp')
                    img.save(temp,format=fmt);os.replace(temp,folder/name)
                    target=ROOT/'static'/name
                    temp=target.with_suffix('.tmp');img.save(temp,format=fmt);os.replace(temp,target)
            except (ValueError,OSError,TypeError):
                require(False,'Invalid image or image too large.',400)
            audit(c,u,'Branding updated',kind)
            return {'ok':True}
'''+anchor)
src=src.replace("1500000 if path=='/api/profile-avatar' else 100000","2600000 if path=='/api/branding-upload' else 1500000 if path=='/api/profile-avatar' else 100000")
# Restore persistent artwork before the server starts.
src+="\n"
needle="        if website_release_notice.marker(self,method,path): return"
assert src.count(needle)==1
src=src.replace(needle,'''        if method=='GET' and path in ('/mdpd-homepage-banner.jpg','/mdpd-official-logo.png','/mdpd-reference-badge.webp'):
            from pathlib import Path
            asset=Path('/data/branding')/path[1:]
            if asset.is_file():
                raw=asset.read_bytes()
                self.send_response(200);self.send_header('Content-Type',{'jpg':'image/jpeg','png':'image/png','webp':'image/webp'}[path.rsplit('.',1)[1]]);self.send_header('Cache-Control','no-store');self.send_header('Content-Length',str(len(raw)));self.end_headers();self.wfile.write(raw);return
'''+needle)
p.write_text(src)
with (root/'app.js').open('a') as f:
    f.write(r"""
function dpdBrandingPanel(){
 if(!S?.user||Number(S.user.level)!==7)return;
 const bar=document.querySelector('.topbar');if(!bar||bar.querySelector('.dpd-brand-upload'))return;
 const b=document.createElement('button');b.type='button';b.className='dpd-brand-upload';b.textContent='Branding';
 b.onclick=()=>{
  const kind=confirm('Upload homepage banner? Choose Cancel to upload badge instead.')?'banner':'badge';
  const input=document.createElement('input');input.type='file';input.accept='image/png,image/jpeg,image/webp';
  input.onchange=async()=>{
   try{
    const file=input.files[0];if(!file)return;
    if(file.size>1800000)throw new Error('Choose an image smaller than 1.8 MB.');
    const image=await new Promise((resolve,reject)=>{const reader=new FileReader();reader.onload=()=>resolve(String(reader.result).split(',')[1]);reader.onerror=reject;reader.readAsDataURL(file)});
    await api('branding-upload',{kind,image});alert('Artwork saved.');location.reload();
   }catch(e){alert(e.message||'Upload failed.')}
  };input.click();
 };bar.append(b);
}
if(typeof document!=='undefined'){
 const start=()=>{new MutationObserver(dpdBrandingPanel).observe(document.body,{childList:true,subtree:true});dpdBrandingPanel()};
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start);else start();
}
""")

# Dallas homepage layout, preserving the original sign-in controls and public resources.
with (root/'app.js').open('a') as f:
    f.write(r"""
function dpdHomepage(){
 const hero=document.querySelector('.landing-public .landing-hero');
 if(!hero||hero.dataset.dpdHome)return;
 const page=hero.closest('.landing-public'),header=page.querySelector('.pubnav'),content=page.querySelector('.landing-leadership');
 if(!header||!content)return;
 hero.dataset.dpdHome='1';page.classList.add('dpd-home-theme');
 const brand=header.querySelector('.landing-header-brand');
 if(brand)brand.innerHTML='<img src="/mdpd-reference-badge.webp" alt="Dallas Police roleplay badge"><span><strong>DALLAS<br>POLICE DEPARTMENT</strong><small>PERSONNEL PORTAL</small></span>';
 const nav=header.querySelector('.landing-nav');
 if(nav)nav.innerHTML='<a href="/#mdpd-home">Home</a><a href="/#about-mdpd">About DPD</a><a href="/#executive-staff">Command Staff</a><a href="/#mdpd-divisions">Divisions</a><a href="/api/mdpd-apply">DPD Application</a><a href="/api/mdpd-contact">Support</a><a href="/?view=login" data-landing-login>Personnel Sign In</a>';
 const quick=content.querySelector('.landing-quicklinks');
 if(quick)quick.innerHTML=[['▤','DPD Application','Apply to join our roleplay department','/api/mdpd-apply'],['◇','About DPD','Learn about our department','/#about-mdpd'],['♟','Command Staff','Meet departmental leadership','/#executive-staff'],['◉','Support Center','Create or manage a support ticket','/api/mdpd-contact']].map(x=>'<a href="'+x[3]+'"><i aria-hidden="true">'+x[0]+'</i><span><strong>'+x[1]+'</strong><small>'+x[2]+'</small></span><b>›</b></a>').join('');
 const panels=document.createElement('section');panels.className='dpd-home-panels';panels.innerHTML='<article><h2>Office of the Command Staff</h2><div><img src="/mdpd-official-logo.png" alt=""><span><strong>Welcome to the Dallas Police Department Personnel Portal</strong><p>Manage reports, training, divisions, forms and departmental resources for Atlantic Coast Roleplay.</p></span></div></article><article><h2>Department Announcements</h2><div><span><strong>DPD Personnel Portal</strong><p>Sign in to view current departmental announcements and operational updates.</p><a href="/?view=login">Open personnel portal</a></span></div></article>';
 if(quick)quick.after(panels);
 const banner=hero.querySelector('.mdpd-home-banner');if(banner)banner.src='/mdpd-homepage-banner.jpg?v=dpd-home-5';
}
if(typeof document!=='undefined'){
 const init=()=>{dpdHomepage();new MutationObserver(dpdHomepage).observe(document.body,{childList:true,subtree:true})};
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
}
""")
with (root/'style.css').open('a') as f:
    f.write("""
.dpd-home-theme{background:#f4f6fa;color:#101b30}
.dpd-home-theme .pubnav{background:#071b3c!important;color:white!important;display:flex!important;flex-wrap:wrap;align-items:center;padding:12px 24px!important;gap:18px;border-bottom:4px solid white}
.dpd-home-theme .landing-header-brand{display:flex;align-items:center;gap:12px;color:white!important;text-decoration:none}
.dpd-home-theme .landing-header-brand img{width:66px;height:76px;object-fit:contain}
.dpd-home-theme .landing-header-brand strong{font-size:22px;line-height:1.05;font-style:italic;color:white}
.dpd-home-theme .landing-header-brand small{display:block;color:white;letter-spacing:2px;font-size:11px}
.dpd-home-theme .landing-nav-wrap{flex:1;background:transparent!important;min-width:0}
.dpd-home-theme .landing-nav{display:flex;flex-wrap:wrap;justify-content:space-around;gap:10px;background:transparent!important}
.dpd-home-theme .landing-nav a{color:white!important;font-weight:650;white-space:nowrap}
.dpd-home-theme .landing-intro{padding:0!important;max-width:none!important;width:100%!important;min-height:0!important}
.dpd-home-theme .mdpd-home-banner{display:block;width:100%!important;height:auto!important;object-fit:contain!important;position:static!important}
.dpd-home-theme .landing-hero-copy{display:none!important}
.dpd-home-theme .landing-hero{padding:0!important;min-height:0!important;max-width:none!important}
.dpd-home-theme .landing-quicklinks{display:grid!important;grid-template-columns:repeat(4,minmax(0,1fr));gap:16px;padding:22px 24px;background:#f4f6fa}
.dpd-home-theme .landing-quicklinks a{display:flex;align-items:center;gap:14px;background:#0b2248!important;color:white!important;border-radius:9px;padding:18px;text-decoration:none;min-height:90px}
.dpd-home-theme .landing-quicklinks i{font-size:32px;font-style:normal}
.dpd-home-theme .landing-quicklinks strong,.dpd-home-theme .landing-quicklinks small{display:block;color:white}
.dpd-home-theme .landing-quicklinks small{font-size:12px;font-weight:400;margin-top:5px}
.dpd-home-theme .landing-quicklinks b{margin-left:auto;color:white}
.dpd-home-panels{display:grid;grid-template-columns:1fr 1fr;gap:20px;padding:0 24px 24px}
.dpd-home-panels article{border:1px solid #d6deeb;background:white;border-radius:9px;overflow:hidden}
.dpd-home-panels h2{font-size:19px;margin:0;padding:14px 18px;background:#0b2248;color:white}
.dpd-home-panels article>div{display:flex;gap:14px;padding:18px;align-items:center}
.dpd-home-panels img{width:76px;height:88px;object-fit:contain}
.dpd-home-panels p{margin:8px 0;font-size:14px}
@media(max-width:1000px){.dpd-home-theme .landing-quicklinks{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:560px){.dpd-home-theme .landing-quicklinks,.dpd-home-panels{grid-template-columns:1fr;padding:12px}.dpd-home-theme .pubnav{padding:10px!important}}
""")

with (root/'style.css').open('a') as f:
    f.write("""
.landing-public.landing-login-route .landing-login-shell{max-width:1180px;margin:36px auto;display:grid;grid-template-columns:1fr 1fr;border-radius:16px;overflow:hidden;box-shadow:0 18px 60px #071b3c30;background:white}
.landing-login-route .landing-login-brand{background:linear-gradient(180deg,#07162d66,#07162df5),url('/mdpd-homepage-banner.jpg?v=dpd-login-6') center top/auto 100% no-repeat!important;color:white!important;padding:36px!important;min-height:540px}
.landing-login-route .login-brand-top img{width:90px;height:108px;object-fit:contain}
.landing-login-route .landing-login-brand h2{color:white!important;font-size:clamp(28px,4vw,48px);font-style:italic;line-height:1.1}
.landing-login-route .login-brand-rule{background:linear-gradient(90deg,#367bff,#fff,#dc253b)!important;height:4px}
.landing-login-route .landing-login-content{background:white!important;color:#102747!important;padding:40px!important}
.landing-login-route .landing-login-content h2,.landing-login-route .landing-login-content label{color:#102747!important}
.landing-login-route .landing-login-content input{background:#f7f9fc!important;color:#102747!important;border:1px solid #c5d0df!important;border-radius:8px;min-height:46px}
.landing-login-route .landing-login-content .primary{background:#0b2248!important;color:white!important;border-radius:8px;min-height:46px}
.landing-login-route .landing-login-content .discord-button{background:#344e82!important;color:white!important}
.landing-login-route .landing-login-content .landing-auth{box-shadow:none!important;border:0!important;background:white!important}
.landing-login-route .landing-login-back{color:#102747!important}
@media(max-width:760px){.landing-public.landing-login-route .landing-login-shell{grid-template-columns:1fr;margin:12px}.landing-login-route .landing-login-brand{min-height:260px;padding:24px!important}.landing-login-route .landing-login-content{padding:24px!important}}
""")

with (root/'app.js').open('a') as f:
    f.write(r"""
function dpdPublicRefresh(){
 const page=document.querySelector('.dpd-home-theme'),content=page?.querySelector('.landing-leadership');
 if(!content||content.dataset.refresh)return;
 content.dataset.refresh='1';
 const quick=content.querySelector('.landing-quicklinks');
 if(quick){
 const heading=document.createElement('section');heading.className='dpd-welcome';heading.innerHTML='<small>ATLANTIC COAST ROLEPLAY · DALLAS POLICE</small><h1>Serve with purpose.</h1><p>Explore our department, meet our leadership and begin your roleplay career.</p><a href="/api/mdpd-apply">Apply to DPD</a> <a href="/api/mdpd-contact">Contact support</a>';quick.before(heading);
 quick.innerHTML=[['01','DPD Application','Begin your departmental application','/api/mdpd-apply'],['02','Department Leadership','Meet the command staff','/#executive-staff'],['03','Specialized Divisions','Explore departmental opportunities','/#mdpd-divisions'],['04','Support Center','Get assistance or check your messages','/api/mdpd-contact']].map(x=>'<a href="'+x[3]+'"><i>'+x[0]+'</i><span><strong>'+x[1]+'</strong><small>'+x[2]+'</small></span><b>›</b></a>').join('');
 }
 const features=content.querySelector('.landing-features');if(features)features.hidden=true;
 const values=content.querySelector('.landing-values');if(values)values.hidden=true;
}
if(typeof document!=='undefined'){
 const start=()=>{dpdPublicRefresh();new MutationObserver(dpdPublicRefresh).observe(document.body,{childList:true,subtree:true})};
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start);else start();
}
""")
with (root/'style.css').open('a') as f:
    f.write("""
.dpd-welcome{padding:36px 24px 20px;text-align:center;background:#fff;border-bottom:1px solid #dce4ef}
.dpd-welcome small{letter-spacing:2px;color:#52647e;font-weight:700}
.dpd-welcome h1{font-size:clamp(30px,5vw,48px);color:#081b3b;margin:12px 0}
.dpd-welcome p{color:#52647e;margin:0 0 22px}
.dpd-welcome a{display:inline-block;padding:12px 20px;background:#102747;color:white!important;border-radius:7px;text-decoration:none;margin:4px}
.dpd-welcome a:last-child{background:#e9eef6;color:#102747!important}
.dpd-home-theme .landing-leadership [hidden]{display:none!important}
.dpd-home-theme .landing-about,.dpd-home-theme .landing-executive,.dpd-home-theme .landing-divisions,.dpd-home-theme .landing-contact{background:#fff!important;border:1px solid #dce4ef;border-radius:12px;margin:20px auto;padding:28px}
.dpd-home-theme .landing-quicklinks i{font-size:22px;color:#c7d5ec}
""")
