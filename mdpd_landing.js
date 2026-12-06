
function mdpdExecutiveDirectory(){
 const staff=[['Chief of Police','J. Prince','1L-01','Department Oversight','JP'],['Assistant Chief','Vacant','1L-02','Head of Administration',''],['Deputy Chief','Vacant','1L-03','Head of Personnel',''],['Commander','A. Richards','1L-04','Human Resources CO','AR'],['Captain','Vacant','1L-05','Patrol Operations CO',''],['Captain','Vacant','1L-06','Field Training Operations CO','']];
 return '<section class="mdpd-executive" id="executive-staff"><small class="landing-kicker">OFFICE OF COMMAND STAFF</small><h2>Meet our leadership</h2><p>Executive leadership overseeing our roleplay department and personnel.</p><div class="landing-leaders">'+[staff[0],staff[3]].map(x=>'<article><div class="landing-initials">'+x[4]+'</div><div><small>'+x[0]+'</small><h3>'+x[1]+'</h3><p>'+x[2]+' · ACTIVE</p><p>'+x[3]+'</p></div></article>').join('')+'</div><h3>Executive staff directory</h3><div class="landing-directory">'+staff.map(x=>'<article><div><strong>'+x[0]+'</strong><small>'+x[3]+'</small></div><div><strong>'+x[1]+'</strong><small>'+x[2]+'</small></div><span class="'+(x[4]?'filled':'')+'">'+(x[4]?'Active':'Vacant')+'</span></article>').join('')+'</div></section>';
}
function mdpdLandingNav(){return '<nav class="landing-nav" aria-label="Public navigation"><a href="#mdpd-home">Home</a><a href="#department-services">Department</a><a href="#executive-staff">Executive Staff</a><a href="/api/mdpd-apply">Apply for MDPD</a><a class="landing-login-link" href="#mdpd-sign-in">Personnel Login</a></nav>'}
function mdpdModernLanding(){
 const hero=document.querySelector('.public .hero');if(!hero||hero.dataset.mdpdLanding)return;
 const panel=hero.querySelector('.panel');if(!panel||!hero.querySelector('a[href="/api/mdpd-apply"]'))return;
 const root=hero.closest('.public'),header=root.querySelector('.pubnav');if(!header)return;
 // Only enhance the signed-out recruitment landing page; leave login controls and handlers in place.
 hero.dataset.mdpdLanding='yes';hero.id='mdpd-home';hero.classList.add('landing-hero');root.classList.add('landing-public');
 const nav=document.createElement('div');nav.className='landing-nav-wrap';nav.innerHTML=mdpdLandingNav();header.append(nav);

 // Retain the actual sign-in DOM and its delegated handlers, but separate it from the hero.
 const signIn=document.createElement('section');signIn.className='landing-signin-section';signIn.id='mdpd-sign-in';
 signIn.innerHTML='<div class="landing-signin-copy"><small class="landing-kicker">PERSONNEL ACCESS</small><h2>Welcome back.</h2><p>Sign in to your departmental workspace to access your records, training and operational resources.</p><p>Use your linked Discord account or your existing portal credentials.</p></div>';
 panel.removeAttribute('id');panel.classList.add('landing-auth');signIn.append(panel);
 for(const child of [...hero.children])child.hidden=true;
 const intro=document.createElement('section');intro.className='landing-intro';intro.innerHTML='<img src="/mdpd-official-logo.png" alt="MDPD logo"><small class="landing-kicker">ATLANTIC COAST ROLEPLAY</small><h1>Your department.<br><span>Connected.</span></h1><p>Welcome to the Miami-Dade Police Department Personnel Portal. Access training, departmental resources and personnel services in one dedicated roleplay workspace.</p><p class="landing-motto">Professionalism · Integrity · Accountability</p>';
 hero.prepend(intro);
 for(const c of panel.querySelectorAll('.mdpd-recruitment-cta'))c.hidden=true;
 const content=document.createElement('div');content.className='landing-leadership';
 content.innerHTML='<div class="landing-values"><small>BUILT FOR OUR ROLEPLAY COMMUNITY</small><div><span>Personnel services</span><span>Field training</span><span>Police operations</span><span>Command oversight</span></div></div><section class="landing-features" id="department-services"><small class="landing-kicker">DEPARTMENT SERVICES</small><h2>Everything your department needs</h2><p>One organized portal for officers, field training personnel and command staff.</p><div class="landing-feature-grid"><article><div class="landing-preview"><span>PERSONNEL DIRECTORY</span><i></i><i></i><i></i><i></i></div><div class="landing-feature-copy"><h3>Personnel services</h3><p>Access your personnel profile, roster, leave records and departmental documentation after signing in.</p></div></article><article><div class="landing-preview training-preview"><span>FIELD TRAINING</span><div class="landing-preview-steps"><b>01</b><b>02</b><b>03</b></div><i></i><i></i></div><div class="landing-feature-copy"><h3>Training & development</h3><p>Review training resources, ride-along evaluations and authorized field training workflows.</p></div></article><article><div class="landing-preview operations-preview"><span>POLICE OPERATIONS</span><i></i><i></i><i></i><i></i></div><div class="landing-feature-copy"><h3>Operational resources</h3><p>Find policies, report writing, divisional resources and other authorized roleplay tools.</p></div></article></div></section>'+mdpdExecutiveDirectory();
 content.append(signIn);
 const footer=document.createElement('footer');footer.innerHTML='MIAMI-DADE POLICE DEPARTMENT · ATLANTIC COAST ROLEPLAY<br>Fictional roleplay community. Not affiliated with any real law enforcement agency.';content.append(footer);hero.after(content);
 for(const section of root.querySelectorAll('.public-features'))if(!section.contains(content)&&!section.contains(panel))section.hidden=true;
}
if(typeof document!=='undefined'){
 const startLanding=()=>{mdpdModernLanding();new MutationObserver(mdpdModernLanding).observe(document.body,{childList:true,subtree:true})};
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',startLanding,{once:true});else startLanding();
}
