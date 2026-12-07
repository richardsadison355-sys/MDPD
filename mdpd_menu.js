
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
 const rail=shell.querySelector('.mdpd-compact-rail');if(rail&&rail!==toggle){rail.hidden=mobile||open;rail.inert=mobile||open;}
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
 mdpdSyncCompactRail(shell,sidebar,mobile);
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

const mdpdNavIcons={
 'Support':'<path d="M3 14v-3a9 9 0 0 1 18 0v3M3 14a2 2 0 0 0 2 2h2v-6H5a2 2 0 0 0-2 2zm18 0a2 2 0 0 1-2 2h-2v-6h2a2 2 0 0 1 2 2zm-4 2v2a3 3 0 0 1-3 3h-3"/>',
 'Workspace':'<path d="m3 10 9-7 9 7v10H3z"/><path d="M9 20v-7h6v7"/>',
 'Personnel':'<circle cx="9" cy="8" r="3"/><path d="M3 20v-2a6 6 0 0 1 12 0v2M16 5a3 3 0 0 1 0 6m2 3a5 5 0 0 1 3 5"/>',
 'Command':'<path d="m12 3 3 6 6 1-4.5 4.5 1 6.5-5.5-3-5.5 3 1-6.5L3 10l6-1z"/>',
 'Personnel / Unit':'<rect x="4" y="5" width="16" height="16" rx="2"/><path d="M9 3h6v4H9zM8 12h8M8 16h8"/>',
 'Police Operations':'<path d="M12 3 21 7v5c0 5-4 8-9 10-5-2-9-5-9-10V7z"/><path d="m9 12 2 2 4-4"/>',
 'Training & Development':'<path d="m2 9 10-5 10 5-10 5zM6 11v6c4 3 8 3 12 0v-6M22 9v6"/>',
 'Administration':'<circle cx="12" cy="12" r="3"/><path d="m9 3-1 3-3 1-2 4 2 2v4l4 3 3-1 3 1 4-3v-4l2-2-2-4-3-1-1-3z"/>',
 'Other Services':'<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/>'
};
function mdpdRailName(name){return ({'Personnel / Unit':'Unit','Police Operations':'Operations','Training & Development':'Training','Administration':'Admin'})[name]||name}
function mdpdRailIcon(name){return '<svg viewBox="0 0 24 24" width="23" height="23" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+(mdpdNavIcons[name]||mdpdNavIcons['Other Services'])+'</svg>'}
function mdpdSyncCompactRail(shell,sidebar,mobile){
 const sections=[...sidebar.querySelectorAll('.management-section')].map(block=>{
  const label=block.querySelector('.management-section-label');const name=label?.dataset.category||label?.textContent.replace(/^[▸▾]\s*/,'').trim();
  const buttons=[...block.querySelectorAll('.navbtn[data-action="nav"][data-id]')].filter(b=>!['Promotions','Promotion Requests'].includes(b.dataset.id)||!!S.promotion_scope?.can_request);
  return {name,block,label,buttons,active:buttons.some(b=>b.dataset.id===page)};
 }).filter(x=>x.name&&x.buttons.length);
 if(!sections.length)return;
 let rail=shell.querySelector('.mdpd-compact-rail');
 if(!rail){rail=document.createElement('nav');rail.className='mdpd-compact-rail';rail.setAttribute('aria-label','Compact personnel navigation');sidebar.before(rail);}
 const collapsed=shell.classList.contains('mdpd-menu-collapsed');
 rail.hidden=mobile||!collapsed;rail.inert=rail.hidden;
 const signature=JSON.stringify(sections.map(x=>[x.name,x.active,x.buttons.map(b=>b.dataset.id)]));
 if(rail.dataset.signature===signature)return;
 rail.dataset.signature=signature;rail.replaceChildren();
 const logo=document.createElement('img');logo.src='/mdpd-official-logo.png';logo.alt='MDPD';logo.className='mdpd-rail-logo';rail.append(logo);
 for(const item of sections){
  const b=document.createElement('button');b.type='button';b.className='mdpd-rail-item';b.title=item.name;b.setAttribute('aria-label','Open '+item.name);b.innerHTML=mdpdRailIcon(item.name);const label=document.createElement('span');label.textContent=mdpdRailName(item.name);b.append(label);if(item.active)b.classList.add('active');
  b.onclick=()=>{
   const search=sidebar.querySelector('.nav-search input');if(search?.value){search.value='';search.dispatchEvent(new Event('input',{bubbles:true}));}
   mdpdSetMenu(shell,true,false);if(item.label?.getAttribute('aria-expanded')==='false')item.label.click();
   item.label?.focus();item.block.scrollIntoView({block:'nearest',behavior:'instant'});
  };rail.append(b);
 }
}
