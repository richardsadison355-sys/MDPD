const fs=require('fs'),vm=require('vm'),assert=require('assert');const ctx={document:{addEventListener(){}},S:{division_list:{command:true,divisions:[{id:'k9',name:'K9',forms:[{id:'division-sop',title:'SOP'}],sop_sections:[['Training','Approved training']]}]}},esc:String,heading:(a,b)=>a+' '+b};vm.createContext(ctx);vm.runInContext(fs.readFileSync('division_center_ui.js','utf8'),ctx);assert(vm.runInContext('divisionCenterView()',ctx).includes('data-division-open="k9"'));assert(vm.runInContext("divisionDetailView('k9')",ctx).includes('/api/division-pdf/k9/division-sop.pdf'));assert(vm.runInContext("divisionDetailView('swat')",ctx).includes('restricted'));console.log('In-app division tiles and access tests passed.');
ctx.S={division_list:{divisions:[]},division_applications:{eligible:true,templates:[{id:'k9',name:'K9'},{id:'swat',name:'SWAT'}],records:[]}};
assert(vm.runInContext('divisionCenterView()',ctx).includes('data-division-open="swat"'));
assert(!vm.runInContext('divisionCenterView()',ctx).includes('Division Applications & Tests'));
let locked=vm.runInContext("divisionDetailView('k9')",ctx);
assert(locked.includes('Apply to this division')&&!locked.includes('/api/division-pdf/')&&!locked.includes('data-form-open'));
ctx.S.division_applications.records=[{id:1,division:'k9',status:'Pending Review'}];
assert(!vm.runInContext("divisionDetailView('k9')",ctx).includes('Apply to this division'));
console.log('Application-only division tiles and pending-state tests passed.');
