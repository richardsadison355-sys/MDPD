const discordMessages={browser:'Your browser did not return the login security cookie. Open the portal in Safari or Chrome directly (not the Discord in-app browser), allow cookies, and start a new Discord login in the same tab.',expired:'That login attempt expired or was already used. Start a fresh Discord login.',cancelled:'Discord authorization was cancelled. Select Authorize to continue.',token:'Discord rejected the token exchange. Command must check the OAuth client ID, client secret and redirect URL.',identity:'Discord identity verification failed. Try a new sign-in.',guild:'The configured Discord server ID and invite could not be verified. Contact command.',membership:'The bot could not confirm server membership. Join ACRP, finish membership screening, and ensure the bot is installed.',rank:'The server role list could not be loaded. Contact command.',account:'Your verified Discord identity could not be linked to an active personnel account. Contact command.',setup:'Discord sign-in is awaiting bot and role configuration. You can still use your personnel login.',local:'Sign in with your personnel account and complete your profile before linking Discord.',unlinked:'An existing personnel account may match this Discord identity. Sign in normally, then link Discord in My Profile, or contact command.',state:'Discord authorization expired or was cancelled. Start a fresh login in the same browser tab.',verify:'Discord verification failed. Confirm server membership, membership screening, approved rank role and bot configuration.'};
function discordAvatar(){const url=(S.discord||{}).avatar_url||'';return /^\/api\/profile-avatar\?v=[0-9a-f]{20}$/.test(url)?'<img class="discord-avatar" src="'+esc(url)+'" alt="Profile picture" referrerpolicy="no-referrer" width="46" height="46">':'<span class="discord-avatar discord-avatar-fallback" aria-label="Profile picture unavailable">'+esc(String(S?.user?.display_name||S?.user?.username||'P').slice(0,1).toUpperCase())+'</span>'}
document.addEventListener('error',e=>{const img=e.target;if(img instanceof HTMLImageElement&&img.classList.contains('discord-avatar')){const fallback=document.createElement('span');fallback.className='discord-avatar discord-avatar-fallback';fallback.textContent=String(S.user?.display_name||S.user?.username||'P').slice(0,1).toUpperCase();img.replaceWith(fallback)}},true);
function discordHeaderAvatar(){if(!S?.user)return;queueMicrotask(()=>{const bar=document.querySelector('.topbar');if(!bar)return;const slot=bar.lastElementChild;if(!slot)return;const avatar=discordAvatar();let wrapper=slot.querySelector('.discord-header-avatar');if(!wrapper){wrapper=document.createElement('span');wrapper.className='discord-header-avatar';slot.prepend(wrapper)}wrapper.innerHTML=avatar;slot.classList.add('discord-avatar-slot');if((S.discord||{}).avatar_url){for(const el of document.querySelectorAll('.sidebar .avatar,.topbar .avatar,.main .profile-avatar,.main .profile-pic,.main .profile-picture')){if(el.closest('.discord-header-avatar,.discord-profile-heading'))continue;if(el.tagName==='IMG'){el.src=S.discord.avatar_url;el.alt='Discord profile picture'}else{el.innerHTML=avatar}}}})}
function discordNotice(){discordHeaderAvatar();queueMicrotask(modernNavigation);const code=new URLSearchParams(location.search).get('discord_status');return (typeof rideSignatureNotice==='function'?rideSignatureNotice():'')+(discordMessages[code]?'<p class="notice" role="alert">'+esc(discordMessages[code])+'</p>':'')}
function discordLogin(){return '<div class="discord-login"><a class="discord-button" href="/api/discord/start">Sign in with Discord</a><label class="discord-remember-device"><input type="checkbox" class="discord-remember-checkbox" autocomplete="off"><span>Remember this device for 30 days</span></label><p class="discord-remember-hint">Use only on your private device. Signing out ends your portal session.</p><p class="muted">Discord may require authorization the first time or when permissions change. Sign in to verify your ACRP membership and join the server if needed. Your Discord rank determines portal permissions. Verified members without an MDPD rank receive minimum Cadet access. Existing personnel should link their original account first.</p><a href="https://discord.gg/Qcabk5txbw" target="_blank" rel="noopener noreferrer">Join Atlantic Coast RP</a>'+discordNotice()+'</div>'}
/* The server records the preference in the one-time OAuth state, never in a client-side auth token. */
function discordRememberHref(remember){return '/api/discord/start'+(remember?'?remember=1':'')}
function discordRememberUpdate(input){
 const block=input.closest('.discord-login');const link=block?.querySelector('a.discord-button');
 if(link)link.setAttribute('href',discordRememberHref(input.checked));
}
document.addEventListener('change',e=>{if(e.target?.matches?.('.discord-remember-checkbox'))discordRememberUpdate(e.target)});
document.addEventListener('click',e=>{const link=e.target?.closest?.('.discord-login a.discord-button');if(!link)return;const input=link.closest('.discord-login')?.querySelector('.discord-remember-checkbox');if(input)discordRememberUpdate(input)},true);
function discordProfileBanner(d){const url=d.banner_url||'';const has=/^\/api\/profile-banner\?v=[0-9a-f]{20}$/.test(url);return '<div class="profile-banner">'+(has?'<img src="'+esc(url)+'" alt="Discord profile banner" referrerpolicy="no-referrer">':'')+'</div><div class="profile-banner-meta"><span>'+esc(d.nitro_status==='verified'?'Discord Nitro verified':d.banner_animation_exception?'Animated banner enabled · account exception':d.nitro_status==='not_eligible'?'Animated banners require full Nitro':'Nitro not verified')+'</span>'+(d.linked?'<a href="/api/discord/link">Refresh Discord verification</a>':'')+'</div>'}
function discordProfile(){const d=S.discord||{};return '<div class="card profile-cover-card">'+discordProfileBanner(d)+'<div class="discord-profile-heading">'+discordAvatar()+'<div><h3>Profile picture</h3><p class="muted">'+esc(S.user.display_name||S.user.username||'Personnel')+'</p></div></div><div class="actions">'+btn('Update picture','profile-avatar-upload','','primary')+btn('Use Discord picture','profile-avatar-reset')+'</div><p class="muted">'+(d.avatar_source==='custom'?'Custom picture':'Discord picture when linked')+'</p>'+discordNotice()+'<p>'+(d.linked?'Linked Discord ID: '+esc(d.linked.discord_id):'Not linked to Discord')+'</p>'+(d.session_rank?'<p>Verified Discord rank: '+esc(d.session_rank)+' · Effective portal level: '+esc(S.user.level)+'</p>':'')+(!d.linked?'<a class="discord-button" href="/api/discord/link">Link my Discord account</a>':'<p class="muted">Contact command to change the linked identity.</p>')+'<p class="muted">Discord access is limited by your approved personnel rank. Local sign-in remains available.</p></div>'}
function discordIntegration(){
 if(n()<5||(roleLevels[S.user.rank]??-1)<5)return empty('Captain+ only.');
 const d=S.discord||{},sync=d.provisioning||{},links=d.links||[],people=(S.roster||[]).filter(t=>t.active&&Number(t.id)!==Number(S.user.id)&&Number(t.level)<=(n()===7?7:n()===6?5:4)&&(roleLevels[t.rank]??99)<=(n()===7?7:n()===6?5:4));
 const opts=[['','Select personnel'],...people.map(t=>[t.id,t.callsign+' · '+(t.display_name||t.fivem)+' · '+t.rank+(links.some(l=>Number(l.user_id)===Number(t.id))?' (linked)':'')])];
 queueMicrotask(()=>{if(document.getElementById('discord-role-results'))discordLoadRoles(false)});
 return heading('Discord Integration','Captain+ · Server membership, bot and role directory')+'<div class="card"><h3>Automatic account provisioning</h3><p>'+esc(sync.status||'Waiting for first sync')+'</p><p>Created: '+esc(sync.created??0)+' · Updated: '+esc(sync.updated??0)+' · Conflicts: '+esc(sync.conflict??0)+' · Strike blocked: '+esc(sync.strike_blocked??0)+'</p><p class="muted">Checks verified server membership every two minutes. Existing name matches require manual ID linking; inactive accounts are never reactivated.</p></div><div class="card"><h3>Atlantic Coast RP</h3><p>'+tag(d.configured?'Configuration present':'Setup required')+'</p><p><a href="https://discord.gg/Qcabk5txbw" target="_blank" rel="noopener noreferrer">Open Discord server invite</a></p>'+(d.bot_invite?'<a class="discord-button" href="'+esc(d.bot_invite)+'" target="_blank" rel="noopener noreferrer">Install / connect Discord bot</a>':'<p class="muted">Set the Discord application and server IDs in Railway to enable bot installation.</p>')+'<p class="muted">All roles load automatically when you open this page. Recognized department rank names map automatically; unmatched and ambiguous roles receive no elevated permissions. Discord cannot grant a higher rank or level than command approved in the portal.</p><p><a href="https://mdpd-discord-bot-production.up.railway.app/" target="_blank" rel="noopener noreferrer">Open bot dashboard / role bindings</a></p><button data-action="discord-load-roles" type="button" class="primary">Refresh server roles</button><div id="discord-role-results" role="status"></div></div><div class="card"><h3>Link personnel account</h3><p class="muted">Select an account within your authority. Use the verified numeric Discord user ID, never a display name.</p><form data-endpoint="discord-bind">'+select('target_id','Personnel',opts)+field('discord_id','Discord user ID','','text','required inputmode="numeric" pattern="[0-9]{15,22}"')+'<div class="formerror"></div><button type="submit" class="primary">Link account</button></form><form data-endpoint="discord-unbind">'+select('target_id','Remove existing link',opts.filter(([id])=>!id||links.some(l=>Number(l.user_id)===Number(id))))+'<div class="formerror"></div><button type="submit">Unlink account</button></form></div>';
}
async function discordLoadRoles(refresh=true){
 const el=document.getElementById('discord-role-results');if(!el)return;el.textContent='Loading roles…';
 try{const r=await api('discord-roles',{refresh});el.innerHTML='<h3>'+esc(r.guild)+'</h3><p>'+esc(r.roles.length)+' server roles</p>'+r.roles.map(x=>'<div class="record"><strong>'+esc(x.name)+'</strong><p class="muted">ID: '+esc(x.id)+' · '+esc(x.rank||'Unmapped')+(x.level===null?'':' · Level '+esc(x.level))+(x.managed?' · Managed role':'')+' · '+esc(x.mapping_source)+' · Discord permission bits '+esc(x.permissions)+'</p></div>').join('');}catch(e){el.textContent=e.message;}
}

async function prepareProfileAvatar(file){
 if(!(file instanceof File)||!file.size||file.size>8*1024*1024)throw new Error('Choose an image under 8 MB.');
 const url=URL.createObjectURL(file);
 try{
 const img=await new Promise((resolve,reject)=>{const i=new Image();i.onload=()=>resolve(i);i.onerror=()=>reject(new Error('Unable to open image.'));i.src=url});
 if(img.naturalWidth*img.naturalHeight>16000000)throw new Error('Image dimensions are too large.');
 const canvas=document.createElement('canvas');canvas.width=canvas.height=256;
 const size=Math.min(img.naturalWidth,img.naturalHeight),ctx=canvas.getContext('2d');ctx.fillStyle='#ffffff';ctx.fillRect(0,0,256,256);ctx.drawImage(img,(img.naturalWidth-size)/2,(img.naturalHeight-size)/2,size,size,0,0,256,256);
 return canvas.toDataURL('image/jpeg',.88).split(',')[1];
 }finally{URL.revokeObjectURL(url)}
}
const managementNavigation=[
 ['Workspace',[['Overview','Dashboard'],['Messages','Inbox']]],
 ['Support',[['Help Needed','Help Needed']]],
 ['Personnel',[['Roster','Roster'],['Attendance','Attendance'],['Activity','Activity Records'],['Leave Requests','Leave Requests'],['LOA Requests','Leave Requests'],['Training Scores','Training Records']]],
 ['Command',[['Promotions','Promotion Requests'],['Promotion Requests','Promotion Requests'],['Report Review','Report Review'],['Form Review','Form Review']]],
 ['Personnel / Unit',[['Ride Along','Ride Along'],['LOA Personnel','LOA Personnel'],['Activity Log','Activity Log'],['Activity Log Review','Activity Log Review']]],
 ['Police Operations',[['Division List','Division List'],['Reports','Police Reports'],['Radio SOP','Radio Procedures'],['SOP Library','Policy Library']]],
 ['Training & Development',[['Evaluation Writing','Field Training Evaluations'],['Training SOP','Training Handbook']]],
 ['Administration',[['Administration','Account Management'],['LOA Management','LOA Management'],['Application Review','Application Review'],['Divisional Application Review','Divisional Application Review'],['Disciplinary Management','Disciplinary Records'],['Discord Integration','Discord Management'],['Audit Logs','Audit Logs']]]
];
const managementNames={...Object.fromEntries(managementNavigation.flatMap(([,items])=>items)),'My Profile':'Profile Settings','My Files':'My Personnel File'};
let managementScroll=0;
let managementSearch='';
const mdpdCollapsedCategories=new Set();
function legacyApplicationTab(id){
 const label=String(id||'').trim().toLowerCase().replace(/[\s_-]+/g,' ');
 return /^(applications?|applications? (center|centre|forms?|portal|hub|tab)|microsoft forms?( (applications?|apps?|portal))?|ms forms?|external applications?|department applications?)$/.test(label);
}
function modernNavigation(){
 if(!S?.user)return;
 const side=document.querySelector('.sidebar'),bar=document.querySelector('.topbar');if(!side||!bar)return;
 for(const b of side.querySelectorAll('.navbtn[data-action="nav"][data-id]')){if(['My Profile','My Files'].includes(b.dataset.id)||legacyApplicationTab(b.dataset.id)||legacyApplicationTab(b.textContent))b.remove()}
 // Official roster is available to every signed-in personnel rank.
 const rosterButtons=[...side.querySelectorAll('.navbtn[data-action="nav"][data-id="Roster"]')];
 let rosterButton=rosterButtons.shift();
 for(const duplicate of rosterButtons)duplicate.remove();
 if(!rosterButton){
  rosterButton=document.createElement('button');rosterButton.type='button';rosterButton.className='navbtn';rosterButton.dataset.action='nav';rosterButton.dataset.id='Roster';rosterButton.textContent='Roster';
  const existingMenu=side.querySelector('.management-menu');
  if(existingMenu){
   let personnel=[...existingMenu.querySelectorAll('.management-section')].find(x=>x.querySelector('.management-section-label')?.dataset.category==='Personnel');
   if(!personnel){personnel=document.createElement('section');personnel.className='management-section';const label=document.createElement('div');label.className='management-section-label';label.textContent='Personnel';personnel.append(label);existingMenu.append(personnel)}
   personnel.append(rosterButton);
  }else side.append(rosterButton);
 }
 rosterButton.textContent='Roster';
 const phone=document.querySelector('.phone-tabs');
 if(phone&&!phone.querySelector('[data-id="Roster"]')){
  const mobileRoster=document.createElement('button');mobileRoster.type='button';mobileRoster.dataset.action='nav';mobileRoster.dataset.id='Roster';mobileRoster.textContent='Roster';
  const home=phone.querySelector('[data-id="Overview"]');if(home)home.after(mobileRoster);else phone.prepend(mobileRoster);
 }
 // The Support category contains a single website ticket queue, not a standalone workspace tab.
 for(const old of side.querySelectorAll('.navbtn[data-id="Support"]'))old.remove();
 const supportSection=side.querySelector('.management-section[data-support-category]');
 let supportButton=side.querySelector('.navbtn[data-id="Help Needed"]');
 if(S.support_desk?.allowed&&!supportButton){
   supportButton=document.createElement('button');supportButton.type='button';supportButton.className='navbtn';supportButton.dataset.action='nav';supportButton.dataset.id='Help Needed';supportButton.textContent='Help Needed';
   const existingMenu=side.querySelector('.management-menu');
   if(existingMenu){
     const block=document.createElement('section');block.className='management-section';block.dataset.supportCategory='yes';
     const label=document.createElement('button');label.type='button';label.className='management-section-label';label.dataset.category='Support';label.textContent='Support';label.style.cssText='width:100%;text-align:left;cursor:pointer;background:transparent;border:0;color:inherit';
     label.onclick=()=>{const input=existingMenu.querySelector('.nav-search input');if(input?.value.trim())return;if(mdpdCollapsedCategories.has('Support'))mdpdCollapsedCategories.delete('Support');else mdpdCollapsedCategories.add('Support');input?.dispatchEvent(new Event('input'))};
     block.append(label,supportButton);existingMenu.append(block);existingMenu.querySelector('.nav-search input')?.dispatchEvent(new Event('input'));
   }else side.append(supportButton);
 }else if(!S.support_desk?.allowed){supportButton?.remove();supportSection?.remove();}
 if(S.support_desk?.allowed&&!bar.querySelector('.website-support-tag')){const badge=document.createElement('span');badge.className='website-support-tag';badge.textContent='SUPPORT';bar.append(badge)}
 else if(!S.support_desk?.allowed)bar.querySelector('.website-support-tag')?.remove();
 const buttons=[...side.querySelectorAll('.navbtn[data-action="nav"][data-id]')];
 if(buttons.length&&!side.querySelector('.management-menu')){
  const originalGroups=new Map();
  let group='Other Services';
  for(const el of side.querySelectorAll('.navlabel,.navbtn[data-action="nav"][data-id]')){
   if(el.classList.contains('navlabel'))group=el.textContent.trim();
   else originalGroups.set(el,group);
  }
  const menu=document.createElement('nav');menu.className='management-menu';menu.setAttribute('aria-label','Personnel navigation');
  const search=document.createElement('div');search.className='nav-search';
  const input=document.createElement('input');input.type='search';input.placeholder='Search pages';input.setAttribute('aria-label','Search navigation');search.append(input);menu.append(search);
  const used=new Set(),sections=[];
  function section(name,entries){
   if(!entries.length)return;
   const block=document.createElement('section');block.className='management-section';if(name==='Support')block.dataset.supportCategory='yes';
   const label=document.createElement('button');label.type='button';label.className='management-section-label';label.textContent=name;label.style.cssText='width:100%;text-align:left;cursor:pointer;background:transparent;border:0;color:inherit';block.append(label);
   label.onclick=()=>{if(input.value.trim())return; if(mdpdCollapsedCategories.has(name))mdpdCollapsedCategories.delete(name);else mdpdCollapsedCategories.add(name);filter();};
   for(const b of entries){const original=b.textContent.trim();b.textContent=managementNames[b.dataset.id]||original;b.setAttribute('aria-current',page===b.dataset.id?'page':'false');b.classList.toggle('active',page===b.dataset.id);block.append(b);used.add(b)}
   menu.append(block);sections.push(block)
  }
  for(const [name,items] of managementNavigation){const entries=items.flatMap(([id])=>buttons.filter(b=>b.dataset.id===id&&!used.has(b)));section(name,entries)}
  const remaining=new Map();
  for(const b of buttons){if(used.has(b))continue;const old=originalGroups.get(b)||'Other Services';const name=({DEPARTMENT:'Department Services','PERSONNEL SERVICES':'Personnel Services',ADMINISTRATIVE:'Additional Administration',ACCOUNT:'Account Services',FTO:'Training Services','MDPD - POLICE':'Police Services'})[old]||old||'Other Services';if(!remaining.has(name))remaining.set(name,[]);remaining.get(name).push(b)}
  for(const [name,entries] of remaining)section(name,entries);
  for(const label of side.querySelectorAll('.navlabel'))label.hidden=true;
  const brand=side.querySelector('.brand');if(brand)brand.after(menu);else side.prepend(menu);
  input.value=managementSearch;
  const filter=()=>{managementSearch=input.value;const q=input.value.trim().toLowerCase();for(const block of menu.querySelectorAll('.management-section')){const label=block.querySelector('.management-section-label');const name=label.dataset.category||label.textContent;label.dataset.category=name;const collapsed=!q&&mdpdCollapsedCategories.has(name);label.textContent=(collapsed?'▸ ':'▾ ')+name;label.setAttribute('aria-expanded',String(!collapsed));let visible=0;for(const b of block.querySelectorAll('.navbtn')){const permitted=(b.dataset.id!=='Help Needed'||!!S.support_desk?.allowed)&&(!['Promotions','Promotion Requests'].includes(b.dataset.id)||!!S.promotion_scope?.can_request);const match=permitted&&(!q||(b.textContent+' '+b.dataset.id).toLowerCase().includes(q));b.hidden=!match||collapsed;b.style.display=b.hidden?'none':'';if(match)visible++}block.hidden=!visible}};
  input.addEventListener('input',filter);filter();
  side.scrollTop=managementScroll;
  side.addEventListener('scroll',()=>{if(side.isConnected&&(side.clientHeight>0))managementScroll=side.scrollTop},{passive:true});
 }
 for(const b of side.querySelectorAll('.navbtn[data-action="nav"]')){b.classList.toggle('active',page===b.dataset.id);if(page===b.dataset.id)b.setAttribute('aria-current','page');else b.removeAttribute('aria-current')}
 const mobileNames={Overview:'Dashboard',Roster:'Roster','SOP Library':'Policies',Messages:'Inbox'};
 for(const b of document.querySelectorAll('.phone-tabs button')){if(legacyApplicationTab(b.dataset.id)||legacyApplicationTab(b.textContent)){b.remove();continue;}const label=mobileNames[b.dataset.id]||(b.dataset.action==='mobile'?'Menu':b.textContent.trim());const count=b.dataset.id==='Messages'?b.textContent.match(/\(\d+\)/)?.[0]:null;b.textContent=label+(count?' '+count:'')}
 if(!bar.querySelector('.nav-breadcrumb')){const crumb=document.createElement('div');crumb.className='nav-breadcrumb';crumb.textContent=managementNames[page]||page;bar.prepend(crumb)}
 const wrapper=bar.querySelector('.discord-header-avatar');
 if(wrapper){
  const navigate=target=>{const y=window.scrollY,x=window.scrollX;if(side.clientHeight>0)managementScroll=side.scrollTop;page=target;render();requestAnimationFrame(()=>{window.scrollTo({top:y,left:x,behavior:'instant'});const nav=document.querySelector('.sidebar');if(nav&&nav.clientHeight>0)nav.scrollTop=managementScroll})};
  wrapper.setAttribute('role','button');wrapper.setAttribute('tabindex','0');wrapper.setAttribute('aria-label','Open Profile Settings');wrapper.title='Profile Settings';wrapper.onclick=()=>navigate('My Profile');wrapper.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();wrapper.click()}};
  let files=bar.querySelector('.header-files-button');
  if(!files){files=document.createElement('button');files.type='button';files.className='header-files-button';files.setAttribute('aria-label','My Files');files.title='My Files';files.innerHTML='<svg xmlns="http://www.w3.org/2000/svg" width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M8 13h8M8 17h8"/></svg>';wrapper.before(files)}
  files.onclick=()=>navigate('My Files');files.classList.toggle('active',page==='My Files');if(page==='My Files')files.setAttribute('aria-current','page');else files.removeAttribute('aria-current');
  if(page==='My Profile')wrapper.setAttribute('aria-current','page');else wrapper.removeAttribute('aria-current');
 }
}

function mdpdRankLabel(rank){
 const names={Cadet:'MDPD Police Cadet',Probie:'MDPD Police Probie',Officer:'MDPD Police Officer','Senior Police Officer':'MDPD Senior Officer','Police Corporal':'MDPD Police Corporal',Sergeant:'MDPD Police Sergeant',LT:'MDPD Police Lieutenant',Captain:'MDPD Police Captain','Police Commander':'MDPD Police Commander','Deputy Chief':'Deputy Chief of Police','Assistant Chief of Police':'Assistant Chief of Police',Chief:'Chief of Police'};
 return Object.prototype.hasOwnProperty.call(names,rank)?'★》'+names[rank]+'《★':rank;
}
function mdpdLabelRankOptions(root){
 if(!root||!root.querySelectorAll)return;
 for(const select of root.querySelectorAll('select')){
  const opts=[...select.options];
  const ranks=opts.filter(o=>mdpdRankLabel(o.value)!==o.value);
  if(!ranks.length)continue;
  const rankField=/rank|promotion|proposed/i.test(select.name+' '+select.id);
  if(!rankField&&!(ranks.length>=2&&opts.every(o=>!o.value||mdpdRankLabel(o.value)!==o.value)))continue;
  for(const opt of ranks){
   // Preserve the exact submitted value, including options originally without a value attribute.
   const canonical=opt.value;
   if(opt.textContent.trim()===canonical){opt.value=canonical;opt.textContent=mdpdRankLabel(canonical)}
  }
 }
}
const rankObserver=new MutationObserver(records=>{
 for(const rec of records)for(const node of rec.addedNodes){
  if(node.nodeType!==1)continue;
  if(node.matches('option')&&node.parentElement?.matches('select'))mdpdLabelRankOptions(node.parentElement.parentElement);
  else mdpdLabelRankOptions(node);
 }
});
rankObserver.observe(document.body,{childList:true,subtree:true});
mdpdLabelRankOptions(document.body);
