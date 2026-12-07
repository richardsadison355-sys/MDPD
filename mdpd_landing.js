
function mdpdExecutiveDirectory(){
 const staff=[['Chief of Police','J. Prince','1L-01','Department Oversight','JP'],['Assistant Chief','Vacant','1L-02','Head of Administration',''],['Deputy Chief','Vacant','1L-03','Head of Personnel',''],['Commander','A. Richards','1L-04','Human Resources CO','AR'],['Captain','Vacant','1L-05','Patrol Operations CO',''],['Captain','Vacant','1L-06','Field Training Operations CO','']];
 return '<section class="mdpd-executive" id="executive-staff"><small class="landing-kicker">OFFICE OF COMMAND STAFF</small><h2>Meet our leadership</h2><p>Executive leadership overseeing our roleplay department and personnel.</p><div class="landing-leaders">'+[staff[0],staff[3]].map(x=>'<article><div class="landing-initials">'+x[4]+'</div><div><small>'+x[0]+'</small><h3>'+x[1]+'</h3><p>'+x[2]+' · ACTIVE</p><p>'+x[3]+'</p></div></article>').join('')+'</div><h3>Executive staff directory</h3><div class="landing-directory">'+staff.map(x=>'<article><div><strong>'+x[0]+'</strong><small>'+x[3]+'</small></div><div><strong>'+x[1]+'</strong><small>'+x[2]+'</small></div><span class="'+(x[4]?'filled':'')+'">'+(x[4]?'Active':'Vacant')+'</span></article>').join('')+'</div></section>';
}
function mdpdLandingNav(){return '<nav class="landing-nav" aria-label="Public navigation"><a href="#mdpd-home">Home</a><details><summary>Inside MDPD</summary><div><a href="#about-mdpd">About MDPD</a><a href="#executive-staff">Executive Staff</a></div></details><details><summary>Divisions</summary><div><a href="#mdpd-divisions">Division overview</a><a href="/?view=login">Authorized division resources</a></div></details><details><summary>Resources</summary><div><a href="#department-services">Department Services</a><a href="/api/mdpd-contact">Website Support</a></div></details><a href="#about-mdpd">Community</a><details><summary>Join MDPD</summary><div><a href="/api/mdpd-apply">Apply for MDPD</a><a href="#contact-mdpd">Recruitment questions</a></div></details><a href="#contact-mdpd">Contact Us</a><a class="landing-login-link" href="/?view=login" data-landing-login>Personnel Login</a></nav>'}
const mdpdPublicDestinations=[
 {title:'Home',href:'#mdpd-home',keywords:'homepage welcome'},
 {title:'About MDPD',href:'#about-mdpd',keywords:'mission community department'},
 {title:'Executive Staff',href:'#executive-staff',keywords:'leadership chief command chain of command'},
 {title:'Department Services',href:'#department-services',keywords:'personnel reports training roster leave'},
 {title:'Divisions',href:'#mdpd-divisions',keywords:'k9 swat air marine traffic fto'},
 {title:'Apply for MDPD',href:'/api/mdpd-apply',keywords:'join recruitment application'},
 {title:'Contact & Support',href:'/api/mdpd-contact',keywords:'contact tickets help needed message staff'},
 {title:'Personnel Login',href:'/?view=login',keywords:'login sign in account discord portal'}
];
function mdpdLandingSearchResults(query){
 const q=String(query||'').trim().toLowerCase();
 return q?mdpdPublicDestinations.filter(x=>q.split(/\s+/).every(w=>(x.title+' '+x.keywords).toLowerCase().includes(w))):mdpdPublicDestinations;
}
function mdpdLandingSearchMarkup(){return '<form class="landing-site-search" role="search" aria-label="Search public website"><label class="landing-sr-only" for="mdpd-public-search">Search website</label><input id="mdpd-public-search" type="search" name="q" placeholder="What are you looking for?" autocomplete="off"><button type="submit" aria-label="Search"><svg aria-hidden="true" width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><circle cx="10.5" cy="10.5" r="6.5"/><path d="m16 16 5 5"/></svg></button><div class="landing-search-results" hidden aria-live="polite"></div></form>'}
function mdpdBindLandingSearch(header){
 const f=header.querySelector('.landing-site-search');if(!f)return;
 const input=f.querySelector('input'),results=f.querySelector('.landing-search-results');
 function show(){const matches=mdpdLandingSearchResults(input.value);results.replaceChildren();for(const m of matches){const link=document.createElement('a');link.href=m.href;link.textContent=m.title;results.append(link);}if(!matches.length){const p=document.createElement('p');p.textContent='No matching public pages. Try Contact & Support.';results.append(p);}results.hidden=false;}
 input.addEventListener('input',show);f.addEventListener('submit',e=>{e.preventDefault();const matches=mdpdLandingSearchResults(input.value);if(matches.length===1){location.href=matches[0].href;results.hidden=true;}else show();});
 f.addEventListener('keydown',e=>{if(e.key==='Escape'){results.hidden=true;input.focus();}});f.addEventListener('focusout',e=>{if(e.relatedTarget&&!f.contains(e.relatedTarget))results.hidden=true;});results.addEventListener('click',e=>{if(e.target.closest('a'))results.hidden=true;});
}
function mdpdPublicDivisions(){return '<section class="landing-divisions" id="mdpd-divisions"><small class="landing-kicker">SPECIALIZED OPERATIONS</small><h2>Our divisions</h2><p>Explore our fictional roleplay divisions. Personnel access to divisional resources is granted through the portal.</p><div class="landing-division-grid">'+['K9 Division','Air & Marine Division','SWAT Division','Traffic Division','Field Training Division'].map(x=>'<article><span aria-hidden="true">◆</span><h3>'+x+'</h3><a href="/?view=login">Personnel resources →</a></article>').join('')+'</div></section>'}
function mdpdModernLanding(){
 const hero=document.querySelector('.public .hero');if(!hero||hero.dataset.mdpdLanding)return;
 const panel=hero.querySelector('.panel');if(!panel||!hero.querySelector('a[href="/api/mdpd-apply"]'))return;
 const root=hero.closest('.public'),header=root.querySelector('.pubnav');if(!header)return;
 // Only enhance the signed-out recruitment landing page; leave login controls and handlers in place.
 hero.dataset.mdpdLanding='yes';hero.id='mdpd-home';hero.classList.add('landing-hero');root.classList.add('landing-public');
 // Replace legacy public header actions rather than appending a second navigation bar.
 const originalBrand=null;
 if(originalBrand){header.replaceChildren(originalBrand)}
 else{
  const brandLink=document.createElement('a');brandLink.className='landing-header-brand';brandLink.href='#mdpd-home';brandLink.innerHTML='<img src="/mdpd-official-logo.png" alt="MDPD logo"><span><strong>MIAMI-DADE POLICE DEPARTMENT</strong><small>Excellence in Roleplay · Atlantic Coast Roleplay</small></span>';header.replaceChildren(brandLink);
 }
 for(const control of header.querySelectorAll('button,a,[role="button"]')){
  if(/^(?:log\s*in|login|sign\s*in|sign\s*in\s*to\s*portal|personnel\s*login)$/i.test((control.textContent||'').trim())||/^(?:login|public-login|show-login|sign-in|signin)$/.test(control.dataset.action||''))control.remove();
 }
 const tools=document.createElement('div');tools.className='landing-header-tools';tools.innerHTML=mdpdLandingSearchMarkup()+'<a class="landing-header-cta" href="/api/mdpd-apply">JOIN MDPD</a>';header.append(tools);
 const nav=document.createElement('div');nav.className='landing-nav-wrap';nav.innerHTML=mdpdLandingNav();header.append(nav);const strip=document.createElement('div');strip.className='landing-community-strip';strip.innerHTML='<div><span>ATLANTIC COAST ROLEPLAY</span><span class="landing-roleplay-label">Fictional law enforcement community</span><a href="/api/mdpd-contact">✉ Website support</a></div><a href="/?view=login">Personnel portal ↗</a>';header.before(strip);mdpdBindLandingSearch(header);
 for(const disclosure of nav.querySelectorAll('details')){disclosure.addEventListener('toggle',()=>{if(disclosure.open)for(const other of nav.querySelectorAll('details[open]'))if(other!==disclosure)other.open=false;});disclosure.addEventListener('click',e=>{if(e.target.closest('a'))disclosure.open=false;});}

 // Move the real authentication controls into a closed native dialog; do not duplicate forms.
 const signIn=document.createElement('main');signIn.className='landing-login-page';signIn.hidden=true;signIn.id='mdpd-sign-in';signIn.setAttribute('aria-labelledby','landing-login-title');
 signIn.innerHTML='<div class="landing-login-shell"><aside class="landing-login-brand"><img src="/mdpd-official-logo.png" alt="MDPD logo"><div class="landing-login-banner-copy"><small>ATLANTIC COAST ROLEPLAY</small><h2>MIAMI-DADE<br>POLICE DEPARTMENT</h2><p>Professionalism. Integrity. Accountability.</p><p>Your departmental workspace starts here.</p><small>Fictional roleplay community</small></div></aside><section class="landing-login-content"><a href="/" class="landing-login-back">← Back to homepage</a><small class="landing-kicker">PERSONNEL PORTAL</small><h2 id="landing-login-title">Welcome back.</h2><p>Sign in to your departmental account.</p><div class="landing-login-controls"></div></section></div>';
 panel.removeAttribute('id');panel.classList.add('landing-auth','landing-auth-modal');
 signIn.querySelector('.landing-login-controls').append(panel);
 const loginForm=panel.querySelector('form:has(input[type="password"])');if(loginForm){loginForm.classList.add('landing-local-form');const password=loginForm.querySelector('input[type="password"]');password.autocomplete='current-password';const username=loginForm.querySelector('input[name="username"]');if(username)username.autocomplete='username';}
 // Improve legibility without changing endpoints, field names or the Discord flow.
 const discord=panel.querySelector('.discord-login');if(discord){const details=discord.querySelector('p.muted');if(details){const disclosure=document.createElement('details');disclosure.className='landing-login-help';const title=document.createElement('summary');title.textContent='How Discord sign-in works';details.before(disclosure);disclosure.append(title,details);}}

 // The original Discord login block and password form remain untouched.
 for(const child of [...hero.children])child.hidden=true;
 const intro=document.createElement('section');intro.className='landing-intro landing-banner-only';intro.innerHTML='<img class="mdpd-home-banner" src="/mdpd-homepage-banner.jpg?v=69" width="2048" height="682" alt="" fetchpriority="high"><div class="landing-hero-copy"><small>ATLANTIC COAST ROLEPLAY</small><h1>MIAMI-DADE POLICE DEPARTMENT</h1><div class="landing-red-rule" aria-hidden="true"></div><p>Serving and Protecting Our Community</p><span class="landing-hero-disclaimer">FICTIONAL ROLEPLAY DEPARTMENT</span></div>';
 hero.prepend(intro);
 // Remove the legacy community banner from the MDPD homepage while retaining its source asset.
 for(const el of root.querySelectorAll('.public-banner')){
  if(el!==hero&&!el.contains(hero)&&!el.contains(panel)&&!hero.contains(el))el.remove();
 }
 for(const c of panel.querySelectorAll('.mdpd-recruitment-cta'))c.hidden=true;
 const content=document.createElement('div');content.className='landing-leadership';
 content.innerHTML='<div class="landing-values"><small>BUILT FOR OUR ROLEPLAY COMMUNITY</small><div><span>Personnel services</span><span>Field training</span><span>Police operations</span><span>Command oversight</span></div></div><section class="landing-features" id="department-services"><small class="landing-kicker">DEPARTMENT SERVICES</small><h2>Everything your department needs</h2><p>One organized portal for officers, field training personnel and command staff.</p><div class="landing-feature-grid"><article><div class="landing-preview"><span>PERSONNEL DIRECTORY</span><i></i><i></i><i></i><i></i></div><div class="landing-feature-copy"><h3>Personnel services</h3><p>Access your personnel profile, roster, leave records and departmental documentation after signing in.</p></div></article><article><div class="landing-preview training-preview"><span>FIELD TRAINING</span><div class="landing-preview-steps"><b>01</b><b>02</b><b>03</b></div><i></i><i></i></div><div class="landing-feature-copy"><h3>Training & development</h3><p>Review training resources, ride-along evaluations and authorized field training workflows.</p></div></article><article><div class="landing-preview operations-preview"><span>POLICE OPERATIONS</span><i></i><i></i><i></i><i></i></div><div class="landing-feature-copy"><h3>Operational resources</h3><p>Find policies, report writing, divisional resources and other authorized roleplay tools.</p></div></article></div></section>'+mdpdPublicDivisions()+mdpdExecutiveDirectory();
 const about=document.createElement('div');about.innerHTML=mdpdLandingAbout();content.prepend(about.firstElementChild);const quick=document.createElement('nav');quick.className='landing-quicklinks';quick.setAttribute('aria-label','Department quick links');quick.innerHTML='<a href="#executive-staff"><b>★</b>Office of the Chief</a><a href="#department-services"><b>▤</b>Department Services</a><a href="#about-mdpd"><b>ⓘ</b>About MDPD</a><a href="/api/mdpd-apply"><b>＋</b>Recruitment</a><a href="/?view=login" data-landing-login><b>↗</b>Personnel Portal</a><a href="#contact-mdpd"><b>✉</b>Contact Us</a>';content.prepend(quick);

 const contact=document.createElement('div');contact.innerHTML=mdpdContactSection();content.append(contact.firstElementChild);
 const footer=document.createElement('footer');footer.innerHTML='MIAMI-DADE POLICE DEPARTMENT · ATLANTIC COAST ROLEPLAY<br>Fictional roleplay community. Not affiliated with any real law enforcement agency.';content.append(footer);hero.after(content);root.append(signIn);
 // A failed Discord round-trip returns the user to their sign-in dialog so they can read the existing error.
 if(new URLSearchParams(location.search).get('view')==='login'||new URLSearchParams(location.search).get('discord_status')){for(const child of root.children)if(child!==signIn)child.hidden=true;root.classList.add('landing-login-route');signIn.hidden=false;document.title='Personnel Login | MDPD';}
 for(const section of root.querySelectorAll('.public-features'))if(!section.contains(content)&&!section.contains(panel))section.hidden=true;
}
if(typeof document!=='undefined'){
 const startLanding=()=>{mdpdModernLanding();new MutationObserver(mdpdModernLanding).observe(document.body,{childList:true,subtree:true})};
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',startLanding,{once:true});else startLanding();
}

function mdpdLandingAbout(){
 return '<section class="landing-about" id="about-mdpd"><div class="landing-about-intro"><small class="landing-kicker">ABOUT OUR DEPARTMENT</small><h2>About MDPD</h2><p>The Miami-Dade Police Department is a fictional law enforcement department within Atlantic Coast Roleplay. Our community is built around organized, immersive policing roleplay, professional conduct and a supportive environment for members to develop their skills.</p><p>From cadets to command staff, members work within a structured chain of command, participate in training and follow departmental roleplay procedures. The personnel portal brings our department resources together in one place.</p></div><div class="landing-about-grid"><article><small>01 · OUR MISSION</small><h3>Professional roleplay</h3><p>Promote respectful, consistent and engaging law enforcement roleplay through clear standards and teamwork.</p></article><article><small>02 · OUR PEOPLE</small><h3>Training & growth</h3><p>Support personnel development through academy instruction, field training, feedback and leadership opportunities.</p></article><article><small>03 · OUR STANDARDS</small><h3>Accountability</h3><p>Encourage responsibility, clear communication, fair review and adherence to community and departmental policies.</p></article></div><p class="landing-about-disclaimer">MDPD in Atlantic Coast Roleplay is a fictional community and is not affiliated with any real law enforcement agency.</p></section>';
}

function mdpdContactSection(){
 return '<section class="landing-contact" id="contact-mdpd"><small class="landing-kicker">OFFICE OF COMMAND STAFF · COMMUNITY SUPPORT</small><h2>Contact Us</h2><p>Have a question about Miami-Dade Police Department in Atlantic Coast Roleplay? Send a private message to Command Staff and view their replies in your website ticket box.</p><div class="landing-contact-grid"><article><h3>General inquiries</h3><p>Ask about departmental operations, membership and community information through the ACRP server.</p></article><article><h3>Recruitment &amp; personnel</h3><p>Contact departmental staff through the website for application questions, personnel assistance or portal access support.</p></article></div><a class="landing-contact-discord" href="/api/mdpd-contact">Open Support Center &amp; Check Messages</a><p class="landing-contact-note">Fictional roleplay community only. Do not submit real police reports, emergencies or sensitive personal information through this website.</p></section>';
}
