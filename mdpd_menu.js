
// The same role-filtered sidebar is used on desktop and mobile.
let mdpdDesktopMenuOpen=true;
const mdpdMenuIsMobile=()=>window.matchMedia('(max-width:850px)').matches;
function mdpdSetMenu(shell,open,mobile){
 const sidebar=shell.querySelector('.sidebar'),toggle=shell.querySelector('.mdpd-menu-toggle');
 if(!sidebar||!toggle)return;
 shell.classList.toggle('mdpd-menu-collapsed',!open);
 shell.classList.toggle('drawer-open',mobile&&open);
 sidebar.classList.toggle('open',mobile&&open);
 sidebar.inert=!open;
 sidebar.setAttribute('aria-hidden',String(!open));
 toggle.setAttribute('aria-expanded',String(open));
 toggle.setAttribute('aria-label',open?'Hide navigation menu':'Open navigation menu');
 toggle.title=open?'Hide navigation menu':'Open navigation menu';
 if(!mobile)mdpdDesktopMenuOpen=open;
}
function mdpdSetupMenu(){
 const shell=document.querySelector('.shell'),bar=shell?.querySelector('.topbar'),sidebar=shell?.querySelector('.sidebar');
 if(!shell||!bar||!sidebar)return;
 const mobile=mdpdMenuIsMobile();
 if(!shell.classList.contains('mdpd-menu-ready')){
  shell.classList.add('mdpd-menu-ready');sidebar.id='mdpd-personnel-navigation';
  const button=document.createElement('button');button.type='button';button.className='mdpd-menu-toggle';button.setAttribute('aria-controls',sidebar.id);button.innerHTML='<svg viewBox="0 0 24 24" width="23" height="23" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 6h16M4 12h16M4 18h16"/></svg>';
  bar.prepend(button);
  const close=document.createElement('button');close.type='button';close.className='mdpd-menu-close';close.setAttribute('aria-label','Close navigation menu');close.textContent='Close menu ×';sidebar.prepend(close);
  mdpdSetMenu(shell,!mobile&&mdpdDesktopMenuOpen,mobile);
 }
}
if(typeof document!=='undefined'){
 const start=()=>{mdpdSetupMenu();new MutationObserver(mdpdSetupMenu).observe(document.body,{childList:true,subtree:true});};
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start,{once:true});else start();
 document.addEventListener('click',e=>{
  const shell=document.querySelector('.shell.mdpd-menu-ready');if(!shell)return;
  const control=e.target.closest?.('.mdpd-menu-toggle,.mdpd-menu-close,.phone-scrim');if(!control||!shell.contains(control))return;
  e.preventDefault();e.stopImmediatePropagation();
  const mobile=mdpdMenuIsMobile(),open=control.classList.contains('mdpd-menu-toggle')&&shell.classList.contains('mdpd-menu-collapsed');
  mdpdSetMenu(shell,open,mobile);
  if(mobile&&open)shell.querySelector('.mdpd-menu-close')?.focus();else if(mobile)shell.querySelector('.mdpd-menu-toggle')?.focus();
 },true);
 document.addEventListener('keydown',e=>{
  if(e.key!=='Escape'||document.querySelector('dialog[open]')||!mdpdMenuIsMobile())return;
  const shell=document.querySelector('.shell.mdpd-menu-ready.drawer-open');if(!shell)return;
  mdpdSetMenu(shell,false,true);shell.querySelector('.mdpd-menu-toggle')?.focus();
 });
 const mq=window.matchMedia('(max-width:850px)');
 mq.addEventListener('change',()=>{const shell=document.querySelector('.shell.mdpd-menu-ready');if(shell)mdpdSetMenu(shell,!mq.matches&&mdpdDesktopMenuOpen,mq.matches);});
}
