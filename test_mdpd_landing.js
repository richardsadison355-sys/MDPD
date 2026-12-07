const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');const c=vm.createContext({});vm.runInContext(fs.readFileSync('mdpd_landing.js','utf8'),c);const html=vm.runInContext('mdpdExecutiveDirectory()',c),nav=vm.runInContext('mdpdLandingNav()',c);for(const x of ['J. Prince','A. Richards','1L-01','1L-04','Vacant','Assistant Chief','Deputy Chief'])assert(html.includes(x));for(const x of ['#mdpd-home','#executive-staff','/api/mdpd-apply','/?view=login'])assert(nav.includes(x));console.log('Executive directory and top navigation tests passed.');

assert(nav.includes('#department-services'));const source=fs.readFileSync('mdpd_landing.js','utf8');assert(source.includes("signIn.querySelector('.landing-login-controls').append(panel)"));assert(source.includes('Fictional roleplay community'));assert(source.includes('mdpd-official-logo.png'));console.log('Centered landing hero, services and preserved sign-in layout checks passed.');

const about=vm.runInContext('mdpdLandingAbout()',c);assert(nav.includes('#about-mdpd'));assert(nav.includes('data-landing-login'));assert(about.includes('About MDPD'));assert(about.includes('fictional'));assert(source.includes("document.createElement('main')"));assert(source.includes("get('view')==='login'"));assert(!source.includes('showModal()'));assert(source.includes('root.append(signIn)'));assert(!source.includes('content.append(signIn)'));assert(fs.readFileSync('mdpd_landing.css','utf8').includes('.landing-login-dialog:not([open])'));console.log('Hidden login dialog, retained authentication controls and About MDPD checks passed.');

assert.equal((nav.match(/data-landing-login/g)||[]).length,1);assert(source.includes('header.replaceChildren(brandLink)'));assert(source.includes("autocomplete='current-password'"));assert(fs.readFileSync('mdpd_landing.css','utf8').includes('min-height:680px'));console.log('Single public login action and spacious authentication layout checks passed.');

assert.equal((source.match(/class="mdpd-home-banner"/g)||[]).length,1);assert(source.includes('width="2048" height="682"'));assert(source.includes("root.querySelectorAll('.public-banner')"));console.log('Single uploaded MDPD homepage hero checks passed.');

assert(source.includes('!hero.contains(el))el.remove()'));assert(!source.includes('hero.before(communityBanner)'));assert(fs.readFileSync('mdpd_landing.css','utf8').includes('.public-banner[hidden]'));console.log('Legacy community banner removed; MDPD hero retained.');

const contact=vm.runInContext('mdpdContactSection()',c);assert(nav.includes('#contact-mdpd'));assert(source.includes('<b>✉</b>Contact Us'));assert(contact.includes('id="contact-mdpd"'));assert(contact.includes('/api/mdpd-contact'));console.log('Contact Us top navigation, quick link and private ticket destination checks passed.');

const navy=fs.readFileSync('mdpd_navy_theme.css','utf8'),landingCss=fs.readFileSync('mdpd_landing.css','utf8');
assert(source.includes('landing-site-search')&&source.includes('landing-header-tools')&&source.includes('landing-hero-copy'));
assert(source.includes('Serving and Protecting Our Community')&&source.includes('FICTIONAL ROLEPLAY DEPARTMENT'));
assert(nav.includes('<details>')&&nav.includes('#mdpd-divisions'));
assert.equal(vm.runInContext("mdpdLandingSearchResults('support')[0].href",c),'/api/mdpd-contact');
assert.equal(vm.runInContext("mdpdLandingSearchResults('swat')[0].href",c),'#mdpd-divisions');
assert.equal(vm.runInContext("mdpdLandingSearchResults('nonexistent').length",c),0);
assert(vm.runInContext("mdpdPublicDivisions().includes('Field Training Division')",c));
assert(landingCss.includes('#d8293a')&&landingCss.includes('object-fit:cover!important'));
assert(navy.includes('.mdpd-menu-ready .sidebar')&&navy.includes('#d8293a'));
console.log('Navy/red public masthead, real search destinations, public divisions, hero overlay and authenticated theme checks passed.');

const white=navy.slice(navy.indexOf('/* Bright white personnel workspace'));assert(white.includes('.mdpd-menu-ready .sidebar.open')&&white.includes('background:#fff!important'));assert(white.includes('.shell .main .heading h2')&&white.includes('font-weight:850!important'));assert(white.includes('.landing-public.landing-login-route')&&white.includes('.landing-login-route .landing-auth-modal form button[type=submit]'));assert(!white.includes('.landing-public:not(.landing-login-route)'));assert(white.includes('.shell .main .tag.good')&&white.includes('color:#235536!important'));assert(fs.readFileSync('static/style.css','utf8').endsWith(white));console.log('White authenticated theme, high-contrast login typography, status colors and final stylesheet precedence checks passed.');

const loginRefresh=navy.slice(navy.indexOf('/* Dedicated navy-and-white login experience'));assert(loginRefresh.includes('background:linear-gradient(150deg,#193d67')&&loginRefresh.includes('color:white!important'));assert(loginRefresh.includes('.landing-login-route .landing-login-content')&&loginRefresh.includes('background:#fff!important'));assert(source.includes('login-password-toggle')&&source.includes("password.type=visible?'text':'password'")&&source.includes("toggle.type='button'"));assert(source.includes('login-help-footer')&&source.includes('/api/mdpd-contact'));assert(!loginRefresh.includes('.shell '));assert(fs.readFileSync('static/style.css','utf8').endsWith(loginRefresh));console.log('Dedicated navy-white login layout, existing form preservation, password visibility control, support link and scoped theme checks passed.');
