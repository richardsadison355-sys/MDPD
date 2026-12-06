
function mdpdExecutiveDirectory(){
 const staff=[['Chief of Police','J. Prince','1L-01','Department Oversight','JP'],['Assistant Chief','Vacant','1L-02','Head of Administration',''],['Deputy Chief','Vacant','1L-03','Head of Personnel',''],['Commander','A. Richards','1L-04','Human Resources CO','AR'],['Captain','Vacant','1L-05','Patrol Operations CO',''],['Captain','Vacant','1L-06','Field Training Operations CO','']];
 return '<section class="mdpd-executive" id="executive-staff"><small class="landing-kicker">OFFICE OF COMMAND STAFF</small><h2>Meet our leadership</h2><p>Executive leadership overseeing our roleplay department and personnel.</p><div class="landing-leaders">'+[staff[0],staff[3]].map(x=>'<article><div class="landing-initials">'+x[4]+'</div><div><small>'+x[0]+'</small><h3>'+x[1]+'</h3><p>'+x[2]+' · ACTIVE</p><p>'+x[3]+'</p></div></article>').join('')+'</div><h3>Executive staff directory</h3><div class="landing-directory">'+staff.map(x=>'<article><div><strong>'+x[0]+'</strong><small>'+x[3]+'</small></div><div><strong>'+x[1]+'</strong><small>'+x[2]+'</small></div><span class="'+(x[4]?'filled':'')+'">'+(x[4]?'Active':'Vacant')+'</span></article>').join('')+'</div></section>';
}
function mdpdLandingNav(){return '<nav class="landing-nav" aria-label="Public navigation"><a href="#mdpd-home">Home</a><a href="#about-mdpd">About MDPD</a><a href="#department-services">Department</a><a href="#executive-staff">Executive Staff</a><a href="#contact-mdpd">Contact Us</a><a href="/api/mdpd-apply">Apply for MDPD</a><a class="landing-login-link" href="/?view=login" data-landing-login>Personnel Login</a></nav>'}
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
  const brandLink=document.createElement('a');brandLink.className='landing-header-brand';brandLink.href='#mdpd-home';brandLink.innerHTML='<img src="/mdpd-official-logo.png" alt="MDPD logo"><span>MIAMI-DADE<br>POLICE DEPARTMENT<small>ATLANTIC COAST ROLEPLAY</small></span>';header.replaceChildren(brandLink);
 }
 for(const control of header.querySelectorAll('button,a,[role="button"]')){
  if(/^(?:log\s*in|login|sign\s*in|sign\s*in\s*to\s*portal|personnel\s*login)$/i.test((control.textContent||'').trim())||/^(?:login|public-login|show-login|sign-in|signin)$/.test(control.dataset.action||''))control.remove();
 }
 const nav=document.createElement('div');nav.className='landing-nav-wrap';nav.innerHTML=mdpdLandingNav();header.append(nav);const strip=document.createElement('div');strip.className='landing-community-strip';strip.textContent='ATLANTIC COAST ROLEPLAY  /  FICTIONAL LAW ENFORCEMENT COMMUNITY';header.before(strip);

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
 const intro=document.createElement('section');intro.className='landing-intro landing-banner-only';intro.innerHTML='<h1 class="landing-sr-only">Miami-Dade Police Department — Atlantic Coast Roleplay</h1><img class="mdpd-home-banner" src="/mdpd-homepage-banner.jpg?v=69" width="2048" height="682" alt="Miami-Dade Police Department, Atlantic Coast Roleplay — Service, Integrity, Professionalism, Community" fetchpriority="high">';
 hero.prepend(intro);
 // Remove the legacy community banner from the MDPD homepage while retaining its source asset.
 for(const el of root.querySelectorAll('.public-banner')){
  if(el!==hero&&!el.contains(hero)&&!el.contains(panel)&&!hero.contains(el))el.remove();
 }
 for(const c of panel.querySelectorAll('.mdpd-recruitment-cta'))c.hidden=true;
 const content=document.createElement('div');content.className='landing-leadership';
 content.innerHTML='<div class="landing-values"><small>BUILT FOR OUR ROLEPLAY COMMUNITY</small><div><span>Personnel services</span><span>Field training</span><span>Police operations</span><span>Command oversight</span></div></div><section class="landing-features" id="department-services"><small class="landing-kicker">DEPARTMENT SERVICES</small><h2>Everything your department needs</h2><p>One organized portal for officers, field training personnel and command staff.</p><div class="landing-feature-grid"><article><div class="landing-preview"><span>PERSONNEL DIRECTORY</span><i></i><i></i><i></i><i></i></div><div class="landing-feature-copy"><h3>Personnel services</h3><p>Access your personnel profile, roster, leave records and departmental documentation after signing in.</p></div></article><article><div class="landing-preview training-preview"><span>FIELD TRAINING</span><div class="landing-preview-steps"><b>01</b><b>02</b><b>03</b></div><i></i><i></i></div><div class="landing-feature-copy"><h3>Training & development</h3><p>Review training resources, ride-along evaluations and authorized field training workflows.</p></div></article><article><div class="landing-preview operations-preview"><span>POLICE OPERATIONS</span><i></i><i></i><i></i><i></i></div><div class="landing-feature-copy"><h3>Operational resources</h3><p>Find policies, report writing, divisional resources and other authorized roleplay tools.</p></div></article></div></section>'+mdpdExecutiveDirectory();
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
 return '<section class="landing-contact" id="contact-mdpd"><small class="landing-kicker">OFFICE OF COMMAND STAFF · COMMUNITY SUPPORT</small><h2>Contact Us</h2><p>Have a question about Miami-Dade Police Department in Atlantic Coast Roleplay? Connect with our community through Discord.</p><div class="landing-contact-grid"><article><h3>General inquiries</h3><p>Ask about departmental operations, membership and community information through the ACRP server.</p></article><article><h3>Recruitment &amp; personnel</h3><p>Contact departmental staff through Discord for application questions, personnel assistance or portal access support.</p></article></div><a class="landing-contact-discord" href="https://discord.gg/acrp2026" target="_blank" rel="noopener noreferrer">Join Atlantic Coast Roleplay on Discord</a><p class="landing-contact-note">Fictional roleplay community only. Do not submit real police reports, emergencies or sensitive personal information through this website.</p></section>';
}
