
function mdpdExecutiveDirectory(){
 const staff=[['Chief of Police','J. Prince','1L-01','Department Oversight','JP'],['Assistant Chief','Vacant','1L-02','Head of Administration',''],['Deputy Chief','Vacant','1L-03','Head of Personnel',''],['Commander','A. Richards','1L-04','Human Resources CO','AR'],['Captain','Vacant','1L-05','Patrol Operations CO',''],['Captain','Vacant','1L-06','Field Training Operations CO','']];
 return '<section class="mdpd-executive" id="executive-staff"><small class="landing-kicker">OFFICE OF COMMAND STAFF</small><h2>Meet our leadership</h2><p>Executive leadership overseeing our roleplay department and personnel.</p><div class="landing-leaders">'+[staff[0],staff[3]].map(x=>'<article><div class="landing-initials">'+x[4]+'</div><div><small>'+x[0]+'</small><h3>'+x[1]+'</h3><p>'+x[2]+' · ACTIVE</p><p>'+x[3]+'</p></div></article>').join('')+'</div><h3>Executive staff directory</h3><div class="landing-directory">'+staff.map(x=>'<article><div><strong>'+x[0]+'</strong><small>'+x[3]+'</small></div><div><strong>'+x[1]+'</strong><small>'+x[2]+'</small></div><span class="'+(x[4]?'filled':'')+'">'+(x[4]?'Active':'Vacant')+'</span></article>').join('')+'</div></section>';
}
function mdpdLandingNav(){return '<nav class="landing-nav" aria-label="Public navigation"><a href="#mdpd-home">Home</a><a href="#executive-staff">Executive Staff</a><a href="/api/mdpd-apply">Apply for MDPD</a><a class="landing-login-link" href="#mdpd-sign-in">Personnel Login</a></nav>'}
function mdpdModernLanding(){
 const hero=document.querySelector('.public .hero');if(!hero||hero.dataset.mdpdLanding)return;
 const panel=hero.querySelector('.panel');if(!panel||!hero.querySelector('a[href="/api/mdpd-apply"]'))return;
 const root=hero.closest('.public'),header=root.querySelector('.pubnav');if(!header)return;
 // Only enhance the signed-out recruitment landing page; leave login controls and handlers in place.
 hero.dataset.mdpdLanding='yes';hero.id='mdpd-home';hero.classList.add('landing-hero');root.classList.add('landing-public');
 const nav=document.createElement('div');nav.className='landing-nav-wrap';nav.innerHTML=mdpdLandingNav();header.append(nav);
 let column=panel;while(column.parentElement!==hero)column=column.parentElement;
 for(const child of [...hero.children])if(child!==column)child.hidden=true;
 const intro=document.createElement('section');intro.className='landing-intro';intro.innerHTML='<small class="landing-kicker">ATLANTIC COAST ROLEPLAY · PERSONNEL SERVICES</small><img src="/mdpd-official-logo.png" alt="MDPD logo"><h1>Miami-Dade<br>Police Department<span>Personnel Portal</span></h1><p class="landing-motto">Professionalism. Integrity. Accountability.</p><p>Your department, connected. Access training, operational resources and personnel services in one secure roleplay workspace.</p><div class="landing-services"><span>Personnel services</span><span>Field training</span><span>Police operations</span></div><small>Fictional roleplay community. Not affiliated with any real law enforcement agency.</small>';
 hero.prepend(intro);panel.id='mdpd-sign-in';panel.classList.add('landing-auth');column.classList.add('landing-auth-column');
 // The application action is available in the top navigation. Keep the real sign-in form visible.
 for(const c of hero.querySelectorAll('.mdpd-recruitment-cta'))c.hidden=true;
 const leaders=document.createElement('div');leaders.className='landing-leadership';leaders.innerHTML=mdpdExecutiveDirectory()+'<footer>MIAMI-DADE POLICE DEPARTMENT · ATLANTIC COAST ROLEPLAY<br>Fictional community personnel portal</footer>';hero.after(leaders);
}
if(typeof document!=='undefined'){
 const startLanding=()=>{mdpdModernLanding();new MutationObserver(mdpdModernLanding).observe(document.body,{childList:true,subtree:true})};
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',startLanding,{once:true});else startLanding();
}
