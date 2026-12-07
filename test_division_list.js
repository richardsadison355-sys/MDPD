const fs=require('fs'),vm=require('vm'),assert=require('assert');const ctx={document:{addEventListener(){}},S:{division_list:{command:true,divisions:[{id:'k9',name:'K9',forms:[{id:'division-sop',title:'SOP'}],sop_sections:[['Training','Approved training']]}]}},esc:String,heading:(a,b)=>a+' '+b};vm.createContext(ctx);vm.runInContext(fs.readFileSync('division_center_ui.js','utf8'),ctx);assert(vm.runInContext('divisionCenterView()',ctx).includes('data-division-open="k9"'));assert(vm.runInContext("divisionDetailView('k9')",ctx).includes('/api/division-pdf/k9/division-sop.pdf'));assert(vm.runInContext("divisionDetailView('swat')",ctx).includes('restricted'));console.log('In-app division tiles and access tests passed.');
ctx.S={division_list:{divisions:[]},division_applications:{eligible:true,templates:[{id:'k9',name:'K9'},{id:'swat',name:'SWAT'}],records:[]}};
assert(vm.runInContext('divisionCenterView()',ctx).includes('data-division-open="swat"'));
assert(!vm.runInContext('divisionCenterView()',ctx).includes('Division Applications & Tests'));
let locked=vm.runInContext("divisionDetailView('k9')",ctx);
assert(locked.includes('Apply to this division')&&!locked.includes('/api/division-pdf/')&&!locked.includes('data-form-open'));
ctx.S.division_applications.records=[{id:1,division:'k9',status:'Pending Review'}];
assert(!vm.runInContext("divisionDetailView('k9')",ctx).includes('Apply to this division'));
console.log('Application-only division tiles and pending-state tests passed.');

ctx.brand=()=>'<div class="brand">MDPD logo</div>';ctx.empty=String;
ctx.S={user:{id:1,display_name:'Captain Test',rank:'Captain',callsign:'1L-1'},division_list:{command:true,divisions:[{id:'k9',name:'K9',forms:[],sop_sections:[]}]},division_applications:{eligible:true,command:true,templates:[{id:'k9',name:'K9',written:[['motivation','Motivation']],common:[['a','Question',['A','B','C']]],specific:[]}],records:[]}};
assert(vm.runInContext("divisionDetailView('k9')",ctx).includes('Divisional Application'));
const preview=vm.runInContext("divisionApplicationForm('k9')",ctx);
assert(preview.includes('MDPD logo')&&preview.includes('recruitment-fields" disabled')&&!preview.includes('data-recruitment-step="start"'));
ctx.S.division_list={divisions:[]};ctx.S.division_applications.command=false;
assert(vm.runInContext("divisionApplicationForm('k9')",ctx).includes('data-recruitment-step="start"'));
console.log('Captain+ branded application preview and applicant submission tests passed.');

ctx.S={division_list:{eligible:true,catalog:['k9','air-marine','swat','traffic','fto'].map(id=>({id,name:id})),divisions:[]},division_applications:{eligible:true,templates:['k9','air-marine','swat','traffic','fto'].map(id=>({id,name:id})),records:[]}};
assert.equal((vm.runInContext('divisionCenterView()',ctx).match(/data-division-open=/g)||[]).length,5);
for(const key of ['k9','air-marine','swat','traffic','fto']){
 const detail=vm.runInContext("divisionDetailView("+JSON.stringify(key)+")",ctx);
 assert(detail.includes('Apply to this division')&&!detail.includes('/api/division-pdf/')&&!detail.includes('data-form-open'));
}
ctx.S={division_list:{eligible:false,catalog:[],divisions:[]},division_applications:{eligible:false,templates:[]}};
assert(vm.runInContext('divisionCenterView()',ctx).includes('Officer rank or higher'));
console.log('Five visible recruitment tiles for unassigned Officer+ and lower-rank denial passed.');

ctx.S={user:{id:1,display_name:'Officer Test',rank:'Officer',callsign:'1L-1'},division_list:{divisions:[]},division_applications:{eligible:true,templates:[{id:'k9',name:'K9',written:[['motivation','Motivation'],['professionalism','Professionalism']],study:[['Handler qualifications','Study content']]}],records:[]}};
const writtenForm=vm.runInContext("divisionApplicationForm('k9')",ctx);
assert(writtenForm.includes('data-written-page="1"')&&writtenForm.includes('data-written-page="2" hidden')&&writtenForm.includes('data-written-page="3" hidden')&&writtenForm.includes('name="quiz_warning"')&&writtenForm.includes('Study content'));
const quizPage=vm.runInContext("divisionQuizPage({division:'k9',position:0,total:20,question:['a','Question',['A','B','C']]})",ctx);
assert(quizPage.includes('name="answer_confirm"')&&quizPage.includes('data-quiz-eliminate')&&!quizPage.includes('data-written-next'));
console.log('Two written steps, quiz warning, study guide, answer confirmation and elimination controls render correctly.');

ctx.S={division_list:{eligible:true,divisions:[],catalog:[{id:'swat',name:'SWAT'}]},division_applications:{eligible:true,templates:[{id:'swat',name:'SWAT'}],records:[{id:5,division:'swat',status:'Approved'}]}};
const noRole=vm.runInContext("divisionDetailView('swat')",ctx);
assert(noRole.includes('View application')&&noRole.includes('matching Discord division role')&&!noRole.includes('/api/division-pdf/')&&!noRole.includes('data-form-open'));

const manageCtx=vm.createContext({S:{user:{id:1},division_access_management:{allowed:true,accounts:[{id:2,username:'test',rank:'Officer',limit:2,active:true,manual:false}],catalog:[{id:'k9',name:'K9'},{id:'swat',name:'SWAT'},{id:'traffic',name:'Traffic'}]}},esc:String});vm.runInContext(fs.readFileSync('division_access_management_ui.js','utf8'),manageCtx);assert(vm.runInContext("mdpdDivisionAccessPanel().includes('Division Access Management')",manageCtx));assert(vm.runInContext("mdpdDivisionAccountId='2';mdpdDivisionDraft=['k9','swat'];mdpdDivisionAccessPanel().includes('2 / 2 selected')&&!mdpdDivisionAccessPanel().includes('Select all divisions')",manageCtx));assert(vm.runInContext("S.division_access_management.accounts[0].limit=5;mdpdDivisionAccessPanel().includes('Select all divisions')",manageCtx));assert(vm.runInContext("S.division_access_management.allowed=false;mdpdDivisionAccessPanel()===''",manageCtx));console.log('Account management division selector, limit and Commander+ UI tests passed.');
