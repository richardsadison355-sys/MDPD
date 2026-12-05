const fs=require('fs'),vm=require('vm'),assert=require('assert');
const ctx={S:{division_list:{command:true,divisions:[{id:'k9',name:'K9 Division'},{id:'fto',name:'Field Training Division'}]}},esc:s=>String(s),heading:(a,b)=>a+' '+b};
vm.createContext(ctx);vm.runInContext(fs.readFileSync('division_center_ui.js','utf8'),ctx);
let html=vm.runInContext('divisionCenterView()',ctx);
assert(html.includes('Division List')&&html.includes('/api/division-list/k9')&&html.includes('/api/division-list/fto')&&!html.includes('/api/division-list/swat'));
ctx.S.division_list={verified:true,divisions:[]};assert(vm.runInContext('divisionCenterView()',ctx).includes('No assigned divisions'));
ctx.S={};assert(vm.runInContext('divisionCenterView()',ctx).includes('href="/api/division-list"'));
const app=fs.readFileSync('static/app.js','utf8');assert(app.includes("case 'Division List':return divisionCenterView();"));
console.log('Division List frontend routing and authorized card rendering passed.');
