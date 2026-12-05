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
