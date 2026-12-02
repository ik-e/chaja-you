// Cross-design exact source checks and bounded overlay, no runtime calls.
// Run from checkout root (node docs/artifacts/planning/lesson-registration-20261130/R01/independent-detail-design/r01-independent-cross-validation-v01-check.cjs).
const fs=require('fs'),path=require('path');const rd=p=>JSON.parse(fs.readFileSync(path.resolve(process.cwd(),p),'utf8'));
function run(s,f,sp,api,ui,ext,arch,patch){
 const out=[],eq=(x,y)=>JSON.stringify(x)===JSON.stringify(y),setEq=(x,y)=>Array.isArray(x)&&Array.isArray(y)&&new Set(x).size===x.length&&new Set(y).size===y.length&&x.length===y.length&&x.every(k=>y.includes(k)),add=(id,name,actual,expected)=>out.push({id,name,actual,expected,pass:eq(actual,expected)}),C=x=>JSON.parse(JSON.stringify(x));
 const checkIds=(a,b)=>setEq(a.map(x=>x.id),b.map(x=>x.id));
 const by=(a,id)=>a.find(x=>x.id===id);
 add("S01","exact 48 story id sets",checkIds(s.stories,api.story_trace)&&checkIds(s.stories,ui.story_trace),true);
 add("S02","exact 349 action id sets",checkIds(s.action_review,sp.actions)&&checkIds(s.action_review,api.action_trace)&&checkIds(s.action_review,ui.action_trace),true);
 add("S03","common and SP exact actor/svo/story membership",s.action_review.filter(x=>{const y=by(sp.actions,x.id);return !y||x.actor!==y.actor||!eq(x.svo,y.svo)||!setEq(x.stories,y.stories)}).map(x=>x.id),[]);
 add("S04","common and API exact actor/svo/story membership",s.action_review.filter(x=>{const y=by(api.action_trace,x.id);return !y||x.actor!==y.actor||!eq(x.svo,y.svo)||!setEq(x.stories,y.story_refs)}).map(x=>x.id),[]);
 add("S05","API and UI exact action semantics and route membership",api.action_trace.filter(x=>{const y=by(ui.action_trace,x.id);return !y||x.actor!==y.actor||!eq(x.svo,y.svo)||!setEq(x.story_refs,y.stories)||!setEq(x.route_refs,y.api_refs)}).map(x=>x.id),[]);
 add("S06","exact 176 flow IDs and name/status/type",checkIds(f.flows,ui.flow_trace)&&f.flows.every(x=>{const y=by(ui.flow_trace,x.id);return x.name===y.name&&x.status===y.status&&x.type===y.type}),true);
 add("S07","exact 34 external goal IDs, story/op/scope/permission",checkIds(s.platform_goal_templates,ext.goals)&&s.platform_goal_templates.every(x=>{const y=by(ext.goals,x.id);return x.story===y.story&&x.operation===y.operation&&x.scope===y.scope&&x.execution_permission===y.execution_permission}),true);
 add("S08","common goal mandatory semantic actions and verification predicates",s.platform_goal_templates.filter(x=>{const y=by(ext.goals,x.id);return !setEq(x.semantic_effects.semantic_all,y.effects.map(t=>t.action))||!eq(x.verification,y.verification)||!eq(x.additional_mandatory,y.additional_mandatory)}).map(x=>x.id),[]);
 add("S09","all actual goals held and supplemental inactive",ext.goals.every(x=>x.actual_support==="HOLD"&&x.actual_delegation==="HOLD"&&x.execution_permission==="unconfirmed_do_not_execute")&&ext.supplemental.every(x=>x.activation==="HOLD"),true);
 add("S10","exact API route id/path/method vs architecture",checkIds(api.routes,arch.route_ownership)&&api.routes.every(x=>{const y=by(arch.route_ownership,x.id);return x.method===y.method&&x.path===y.path&&y.read_only===(x.method==="GET")}),true);
 add("S11","no stored GET runtime provider",arch.route_ownership.filter(r=>r.read_only).every(r=>!r.providers.includes("AC08")&&!r.providers.includes("AC09")),true);
 add("S12","exact transaction IDs and original table references",checkIds(sp.transaction_boundaries,arch.transaction_boundaries)&&sp.transaction_boundaries.every(x=>eq(x.tables,by(arch.transaction_boundaries,x.id).tables)),true);
 function trace(a,u){
  const forward=a.story_trace.flatMap(x=>x.route_refs.filter(id=>!by(a.routes,id).stories.includes(x.id)).map(id=>x.id+":"+id));
  const reverse=a.routes.flatMap(r=>r.stories.filter(id=>!by(a.story_trace,id)?.route_refs.includes(r.id)).map(id=>id+":"+r.id));
  const action=a.action_trace.filter(t=>t.actor==="U"&&t.route_refs.some(id=>!t.story_refs.some(s=>by(a.story_trace,s)?.route_refs.includes(id)))).map(t=>t.id);
  const screen=u.story_trace.flatMap(t=>t.route_refs.filter(id=>!t.screen_refs.some(s=>by(u.screens,s).routes.includes(id)||u.shared_panels.some(p=>p.parents.includes(s)&&p.routes.includes(id)))).map(id=>t.id+":"+id));
  return {forward,reverse,action,screen}
 }
 const before=trace(api,ui);
 add("D01","reproduce original forward mismatch",before.forward,["US06:A14","US13:A10","US18:A11","US30:A17","US41:A16"]);
 add("D02","reproduce original reverse mismatch",before.reverse,["US08:A07","US47:A15"]);
 add("D03","reproduce N02 coverage mismatch",before.action,["N02"]);
 add("D04","reproduce original story screen consumption gaps",before.screen,["US27:H8","US45:A15"]);
 const noScreens=ui.flow_trace.filter(x=>!x.screen_refs.length).map(x=>x.id);
 add("D05","original no-story flows explicitly classified, not forced active",setEq(noScreens,patch.trace_patches.flow_context.map(x=>x.id)),true);
 const aa=C(api),uu=C(ui),push=(xs,x)=>{if(!xs.includes(x))xs.push(x)};
 for(const p of patch.trace_patches.story_route_add){push(by(aa.story_trace,p.story).route_refs,p.route);push(by(aa.routes,p.route).stories,p.story)}
 for(const p of patch.trace_patches.route_story_add){push(by(aa.routes,p.route).stories,p.story);push(by(aa.story_trace,p.story).route_refs,p.route)}
 for(const p of patch.trace_patches.route_story_remove){const r=by(aa.routes,p.route);r.stories=r.stories.filter(x=>x!==p.story)}
 for(const p of patch.trace_patches.screen_story_add){push(by(uu.screens,p.screen).stories,p.story);push(by(uu.story_trace,p.story).screen_refs,p.screen)}
 for(const p of patch.trace_patches.panel_route_add)push(by(uu.shared_panels,p.panel).routes,p.route);
 for(const t of uu.story_trace)t.route_refs=C(by(aa.story_trace,t.id).route_refs);
 const after=trace(aa,uu);
 add("P01","corrected bidirectional trace and UI consumer coverage",after,{forward:[],reverse:[],action:[],screen:[]});
 add("P02","trace corrections preserve paths, action and external scopes",eq(aa.routes.map(r=>[r.id,r.method,r.path]),api.routes.map(r=>[r.id,r.method,r.path]))&&eq(aa.action_trace,api.action_trace),true);
 add("P03","no active controls added to conditional flows",patch.trace_patches.flow_context.every(p=>["CONDITIONAL_LOCAL_RECOVERY_INACTIVE","HOLD_NO_ACTIVE_CONTROL","ACTUAL_SUPPORT_HOLD"].includes(p.mode)&&p.screens.every(id=>!!by(ui.screens,id)||!!by(ui.shared_panels,id))),true);
 add("P04","A15 generic account deletion linkage not claimed",!by(aa.routes,"A15").stories.includes("US47")&&!by(aa.story_trace,"US47").route_refs.includes("A15"),true);
 add("P05","transaction additions are existing relation names",patch.transaction_patches.filter(p=>p.add_candidate_tables).every(p=>p.add_candidate_tables.every(t=>sp.transaction_boundaries.some(tx=>tx.tables.includes(t)))),true);
 add("P06","legacy source recognized as unresolved write, not read or invented migration",patch.transaction_patches.find(p=>p.id==="H1").tx_class,"LEGACY_SOURCE_WRITE_UNRESOLVED");
 return out;
}
const inputs=["docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w05-user-stories.json","docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w05-flow-dependencies.json","docs/artifacts/planning/lesson-registration-20261130/R01/independent-detail-design/r03-independent-service-process-detail.json","docs/artifacts/planning/lesson-registration-20261130/R01/independent-detail-design/r03-independent-api-v01.json","docs/artifacts/planning/lesson-registration-20261130/R01/independent-detail-design/r04-independent-ui-ux-v01.json","docs/artifacts/planning/lesson-registration-20261130/R01/independent-detail-design/r05-independent-external-integration.json","docs/artifacts/planning/lesson-registration-20261130/R01/independent-detail-design/r01-independent-architecture-v01.json"].map(rd);const patch=rd("docs/artifacts/planning/lesson-registration-20261130/R01/independent-detail-design/r01-independent-cross-validation-v01.json");
const checks=run(...inputs,patch);console.log(JSON.stringify({total:checks.length,passed:checks.filter(x=>x.pass).length,results:checks},null,2));if(checks.some(x=>!x.pass))process.exitCode=1;
