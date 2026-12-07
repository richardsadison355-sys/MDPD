const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const source = fs.readFileSync('discord_ui.js','utf8');
const ctx = vm.createContext({
 S:null, location:{search:''}, URLSearchParams, queueMicrotask:fn=>fn(),
 esc:s=>String(s), document:{addEventListener(){},body:{querySelectorAll(){return[]}}},
 MutationObserver:class{observe(){}}
});
vm.runInContext(source,ctx);
assert.match(vm.runInContext('discordLogin()',ctx),/Sign in with Discord/);
assert.equal(vm.runInContext('discordNotice()',ctx),'');
vm.runInContext('modernNavigation()',ctx);
ctx.location.search='?discord_status=expired';
assert.match(vm.runInContext('discordLogin()',ctx),/expired/);
ctx.S={};
assert.match(vm.runInContext('discordLogin()',ctx),/Sign in with Discord/);
console.log('Logged-out Discord login rendering regression tests passed.');

assert.match(vm.runInContext('discordLogin()',ctx),/Remember this device for 30 days/);assert.match(vm.runInContext('discordLogin()',ctx),/class="discord-remember-checkbox" autocomplete="off"/);assert(!vm.runInContext('discordLogin()',ctx).includes(' checked'));assert.equal(vm.runInContext('discordRememberHref(true)',ctx),'/api/discord/start?remember=1');assert.equal(vm.runInContext('discordRememberHref(false)',ctx),'/api/discord/start');console.log('Remember device checkbox is opt-in and selects the correct OAuth route.');
