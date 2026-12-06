from pathlib import Path
import re
p=Path('static/app.js');p.write_text(p.read_text()+'\n'+Path('mdpd_landing.js').read_text())
p=Path('static/style.css');p.write_text(p.read_text()+'\n'+Path('mdpd_landing.css').read_text())
p=Path('static/index.html');s=p.read_text();s=re.sub(r'/app\.js\?v=[^"\x27 ]+','/app.js?v=hamburger-62',s);s=re.sub(r'/style\.css\?v=[^"\x27 ]+','/style.css?v=hamburger-62',s);p.write_text(s)

p=Path('static/app.js');p.write_text(p.read_text()+'''
let mdpdDesktopMenuOpen=false;
function mdpdSidebarMenu(){
 const shell=document.querySelector('.shell'),side=shell?.querySelector('.sidebar'),bar=shell?.querySelector('.topbar');if(!side||!bar)return;
 if(bar.querySelector('.mdpd-menu-toggle'))return;
 side.id='mdpd-personnel-navigation';
 const b=document.createElement('button');b.type='button';b.className='mdpd-menu-toggle';b.setAttribute('aria-controls',side.id);b.innerHTML='<span aria-hidden="true">☰</span> Menu';
 const mobile=()=>matchMedia('(max-width:850px)').matches;
 const sync=()=>{const open=mobile()?side.classList.contains('open'):mdpdDesktopMenuOpen;shell.classList.toggle('mdpd-nav-expanded',mdpdDesktopMenuOpen);b.setAttribute('aria-expanded',String(open));b.setAttribute('aria-label',open?'Hide navigation':'Show navigation');};
 b.onclick=()=>{if(mobile()){const open=side.classList.toggle('open');shell.classList.toggle('drawer-open',open)}else mdpdDesktopMenuOpen=!mdpdDesktopMenuOpen;sync()};
 bar.prepend(b);sync();
 const observer=new MutationObserver(sync);observer.observe(side,{attributes:true,attributeFilter:['class']});
}
if(typeof document!=='undefined'){
 const start=()=>{mdpdSidebarMenu();new MutationObserver(mdpdSidebarMenu).observe(document.body,{childList:true,subtree:true})};
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start,{once:true});else start();
 document.addEventListener('keydown',e=>{if(e.key!=='Escape'||document.querySelector('dialog[open]'))return;const b=document.querySelector('.mdpd-menu-toggle[aria-expanded="true"]');if(b)b.click()});
}
''')
p=Path('static/style.css');p.write_text(p.read_text()+'''
.shell .topbar .mdpd-menu-toggle{display:inline-flex!important;align-items:center;gap:9px;flex:none;min-height:44px;padding:10px 14px;background:#153f2e!important;color:#e6c66d!important;border:1px solid #77905e;border-radius:8px;font-weight:700;cursor:pointer}
.mdpd-menu-toggle span{font-size:21px;line-height:1}
@media(min-width:851px){
.shell:not(.mdpd-nav-expanded){display:grid!important;grid-template-columns:minmax(0,1fr)!important}
.shell:not(.mdpd-nav-expanded)>.sidebar{display:none!important}
.shell:not(.mdpd-nav-expanded)>.content{grid-column:1/-1;width:100%;min-width:0}
.shell.mdpd-nav-expanded>.sidebar{display:flex!important}
.shell .topbar .mobile-nav{display:none!important}
}
@media(max-width:850px){.shell .topbar .mdpd-menu-toggle{padding:8px 10px;font-size:12px}.shell .topbar .mobile-nav{display:none!important}}
''')
