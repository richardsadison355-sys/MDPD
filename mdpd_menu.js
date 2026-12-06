
// Build the top menus from the existing role-filtered navigation, not an independent privilege list.
function mdpdTopGroups(side,scope){
 const used=new Set(),groups=[];
 for(const block of side.querySelectorAll('.management-section')){
  const label=block.querySelector('.management-section-label');
  const name=label?.dataset.category||label?.textContent.replace(/^[▸▾]\s*/,'').trim();
  if(!name)continue;
  const entries=[];
  for(const button of block.querySelectorAll('.navbtn[data-action="nav"][data-id]')){
   const id=button.dataset.id;
   if(!id||used.has(id)||button.disabled||(['Promotions','Promotion Requests'].includes(id)&&!scope?.can_request))continue;
   used.add(id);entries.push({id,label:button.textContent.trim(),source:button});
  }
  if(entries.length)groups.push({name,entries});
 }
 return groups;
}
function mdpdTopClose(nav,except=null){for(const d of nav.querySelectorAll('details[open]'))if(d!==except)d.open=false;}
function mdpdTopAlign(details){
 const list=details.querySelector('.mdpd-top-dropdown');if(!list)return;
 list.classList.remove('align-right');
 if(window.matchMedia('(min-width:851px)').matches&&list.getBoundingClientRect().right>window.innerWidth-12)list.classList.add('align-right');
}
function mdpdTopButton(entry,current){
 const button=document.createElement('button');button.type='button';button.className='mdpd-top-entry';button.dataset.action='nav';button.dataset.id=entry.id;button.textContent=entry.label;
 if(entry.id===current){button.classList.add('active');button.setAttribute('aria-current','page');}
 return button;
}
function mdpdSetupMenu(){
 const shell=document.querySelector('.shell'),bar=shell?.querySelector('.topbar'),side=shell?.querySelector('.sidebar');
 if(!shell||!bar||!side||typeof S==='undefined'||!S?.user)return;
 const groups=mdpdTopGroups(side,S.promotion_scope);
 if(!groups.length)return; // Leave the original navigation available until role-filtered groups exist.
 const account=[{id:'My Profile',label:'Profile Settings'},{id:'My Files',label:'My Personnel File'}];
 const extra=[...side.querySelectorAll('.bottom button[data-action],.bottom a[data-action]')].filter(b=>b.dataset.action!=='nav'&&b.dataset.action!=='mobile'&&!b.disabled);
 const signature=JSON.stringify([page,groups.map(g=>[g.name,g.entries.map(e=>[e.id,e.label])]),extra.map(e=>[e.dataset.action,e.dataset.id,e.textContent])]);
 let nav=bar.querySelector('.mdpd-top-navigation');
 if(nav?.dataset.signature===signature)return;
 if(!nav){nav=document.createElement('nav');nav.className='mdpd-top-navigation';nav.setAttribute('aria-label','Personnel navigation');bar.append(nav);}
 nav.dataset.signature=signature;nav.replaceChildren();
 const brand=document.createElement('div');brand.className='mdpd-top-brand';brand.innerHTML='<img src="/mdpd-official-logo.png" alt="MDPD"><span>MDPD</span>';nav.append(brand);
 const toggle=document.createElement('button');toggle.type='button';toggle.className='mdpd-top-mobile-toggle';toggle.textContent='☰ Menu';toggle.setAttribute('aria-expanded','false');toggle.setAttribute('aria-controls','mdpd-top-categories');nav.append(toggle);
 const tabs=document.createElement('div');tabs.className='mdpd-top-categories';tabs.id='mdpd-top-categories';nav.append(tabs);
 toggle.onclick=()=>{const open=nav.classList.toggle('mobile-open');toggle.setAttribute('aria-expanded',String(open));if(!open)mdpdTopClose(nav);};
 function group(name,entries,isAccount=false){
  const details=document.createElement('details');details.className='mdpd-top-group';
  const summary=document.createElement('summary');summary.textContent=name;
  if(entries.some(e=>e.id===page))summary.classList.add('active');
  const list=document.createElement('div');list.className='mdpd-top-dropdown';list.setAttribute('aria-label',name+' pages');
  for(const entry of entries)list.append(mdpdTopButton(entry,page));
  if(isAccount){
   const seen=new Set();
   for(const source of extra){
    const key=source.dataset.action+':'+(source.dataset.id||'');if(seen.has(key))continue;seen.add(key);
    const control=source.cloneNode(true);control.className='mdpd-top-entry';control.removeAttribute('id');control.removeAttribute('style');control.hidden=false;list.append(control);
   }
   if(!extra.some(b=>b.dataset.action==='logout')){const signout=document.createElement('button');signout.type='button';signout.className='mdpd-top-entry';signout.dataset.action='logout';signout.textContent='Sign out';list.append(signout);}
  }
  details.append(summary,list);tabs.append(details);
  details.addEventListener('toggle',()=>{if(details.open){mdpdTopClose(nav,details);mdpdTopAlign(details);}});
 }
 for(const g of groups)group(g.name,g.entries);
 group('My Account',account,true);
 shell.classList.add('mdpd-top-navigation-ready');side.inert=true;side.setAttribute('aria-hidden','true');
 nav.addEventListener('click',e=>{if(e.target.closest?.('[data-action]'))mdpdTopClose(nav);});
}
if(typeof document!=='undefined'){
 const start=()=>{mdpdSetupMenu();new MutationObserver(mdpdSetupMenu).observe(document.body,{childList:true,subtree:true});};
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start,{once:true});else start();
 document.addEventListener('click',e=>{const nav=document.querySelector('.mdpd-top-navigation');if(nav&&!nav.contains(e.target)){mdpdTopClose(nav);nav.classList.remove('mobile-open');nav.querySelector('.mdpd-top-mobile-toggle')?.setAttribute('aria-expanded','false');}});
 document.addEventListener('keydown',e=>{if(e.key!=='Escape'||document.querySelector('dialog[open]'))return;const nav=document.querySelector('.mdpd-top-navigation');if(!nav)return;const open=nav.querySelector('details[open]');if(open){open.open=false;open.querySelector('summary')?.focus();}else if(nav.classList.contains('mobile-open')){nav.classList.remove('mobile-open');const b=nav.querySelector('.mdpd-top-mobile-toggle');b?.setAttribute('aria-expanded','false');b?.focus();}});
}
