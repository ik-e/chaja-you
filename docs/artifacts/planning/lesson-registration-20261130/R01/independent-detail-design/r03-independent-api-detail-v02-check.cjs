// Read pinned original sources from repository checkout; r03 original must be the exact pinned revision. Static + selected semantic model, no runtime.
const fs=require('fs'),cp=require('child_process'),path=require('path');
const ledger=JSON.parse(fs.readFileSync(path.join(__dirname,'r03-independent-api-detail-v02.json'),'utf8'));
const input=Object.fromEntries(Object.entries(ledger.sources).map(([k,v])=>{const s=cp.execFileSync('git',['show',v.ref+':'+v.path],{encoding:'utf8',maxBuffer:20*1024*1024});const blob=cp.execFileSync('git',['rev-parse',v.ref+':'+v.path],{encoding:'utf8'}).trim();if(blob!==v.blob)throw new Error('source blob mismatch '+k);return [k,v.path.endsWith('.json')?JSON.parse(s):s]}));
function verify(d,L){
 const out=[],add=(id,description,actual,expected)=>out.push({id,description,actual,expected,pass:JSON.stringify(actual)===JSON.stringify(expected)}),eq=(x,y)=>JSON.stringify(x)===JSON.stringify(y),setEq=(a,b)=>a.length===b.length&&new Set(a).size===a.length&&new Set(b).size===b.length&&a.every(x=>b.includes(x));
 const a=d.api,c=d.common,s=d.schema.$defs,o=d.r03,route=L.routes,teams=Object.entries(o.paths).flatMap(([path,ms])=>Object.entries(ms).map(([method,x])=>({path,method:method.toUpperCase(),x}))),by=id=>route.find(x=>x.id===id);
 add("S01","all 43 exact route id/method/path",setEq(route.map(r=>[r.id,r.method,r.path].join("|")),a.routes.map(r=>[r.id,r.method,r.path].join("|"))),true);
 add("S02","all H1-H9 exact method/path/input/output/success/errors and guards",c.routes.every(x=>{let y=by(x.id);return y.method===x.method&&y.path===x.path&&y.pinned.input_def===x.input&&y.pinned.output_def===x.output&&eq(y.pinned.success,x.success)&&eq(y.pinned.errors,x.errors)&&y.pinned.request_and_effect===x.request_and_effect&&y.pinned.preconditions===x.preconditions}),true);
 add("S03","pinned schema roots exist",L.legacy_schema.roots.filter(x=>!s[x]),[]);
 add("S04","actual 9 server methods and paths",c.routes.filter(x=>!d.server.includes(`@app.${x.method.toLowerCase()}("${x.path}")`)).map(x=>x.id),[]);
 add("S05","Python client has every exact route after placeholder normalization",c.routes.filter(x=>!new RegExp('["\\x27]'+x.path.replace(/\{id\}/g,"\\{(?:source_id|reg_id)\\}")+'["\\x27]').test(d.client)).map(x=>x.id),[]);
 add("S06","workspace pins exact legacy contract blobs",["schema","common"].every(k=>d.workspace.pins.some(p=>p.path===L.sources[k].path&&p.blob===L.sources[k].blob)),true);
 add("S07","13 exact team overlap with complete original schemas",route.filter(x=>x.team_original).length,13);
 add("S08","all exact R03 operations copied without mutation",route.filter(x=>x.team_original).every(x=>{const y=teams.find(y=>y.path===x.path&&y.method===x.method).x;return eq(x.team_original.parameters,y.parameters??[])&&eq(x.team_original.requestBody,y.requestBody??null)&&eq(x.team_original.responses,y.responses)}),true);
 add("S09","2 nonoverlap remain adapters",setEq(L.alternatives.map(x=>x.path),["/v1/targets/{target_id}/deletions","/v1/targets/{target_id}/observations"]),true);
 add("S10","21 new candidates have input/output/guard/hold",route.filter(x=>x.status==="NEW_LOGICAL_CANDIDATE_NOT_ADOPTED"&&Array.isArray(x.input_candidate)&&x.output_candidate?.length&&x.hold&&x.guard).length,21);
 add("S11","new output types resolve",route.flatMap(x=>(x.output_candidate??[]).filter(y=>y!=="NO_BODY"&&!L.candidate_output_types[y.replace(/\[\]$/,"")])).length,0);
 add("S12","GET no body candidate and no runtime I/O promised",route.filter(x=>x.read_only&&(x.input_candidate??[]).some(y=>!["path","query"].includes(y.location))).map(x=>x.id),[]);
 add("S13","every new candidate required field has type, range, meaning, sample",route.flatMap(x=>(x.input_candidate??[]).filter(y=>!y.type||!y.range||!y.meaning||!Object.hasOwn(y,"sample")).map(y=>x.id+":"+y.name)),[]);
 add("S14","all output descriptors have full fields and required samples",Object.values(L.candidate_output_types).every(t=>Object.entries(t.fields).every(([k,v])=>v.type&&v.meaning&&Object.hasOwn(v,"range")&&Object.hasOwn(v,"sample")&&Object.hasOwn(v,"required")&&(v.required!==true||Object.hasOwn(t.sample,k)))),true);
 add("S15","all 34 external exact ID/scope/operation/effects/predicates and actual HOLD",setEq(L.goal_contract.goals.map(g=>g.id),d.external.goals.map(g=>g.id))&&L.goal_contract.goals.every(g=>{let x=d.external.goals.find(x=>x.id===g.id);return g.scope===x.scope&&g.operation===x.operation.toUpperCase()&&eq(g.required_effects,x.effects)&&eq(g.verification,x.verification)&&eq(g.additional_mandatory,x.additional_mandatory)&&g.actual==="HOLD"}),true);
 add("S16","all 8 supplemental unchanged HOLD",eq(L.goal_contract.supplemental,d.external.supplemental)&&L.goal_contract.supplemental.every(x=>x.activation==="HOLD"),true);
 add("S17","no LATEST for read/delete/bump",L.goal_contract.goals.filter(g=>["READ","DELETE"].includes(g.operation)||g.id==="PL05-U02").every(g=>!g.requires_latest),true);
 add("S18","read admission no mutation approval",L.goal_contract.goals.filter(g=>g.operation==="READ").every(g=>g.admission==="EXPLICIT_READ_NO_MUTATION_APPROVAL"),true);
 add("S19","source independent store FK and link",["CREATE TABLE IF NOT EXISTS sources","CREATE TABLE IF NOT EXISTS source_assets","previous_source_id TEXT REFERENCES sources(source_id)","source_id        TEXT NOT NULL REFERENCES sources(source_id)"].every(t=>d.store.includes(t)),true);
 add("S20","source consumer reads source_id and historical original",["self.get_source(owner_ref, reg_input[\"source_id\"])","self.get_source(owner_ref, reg[\"source_id\"])","repo.list_sources","repo.insert_source"].every(t=>d.coordinator.includes(t)),true);
 add("S21","source independent tests present not executed",["test_reopen_store_keeps_sources_and_cursors","test_other_owner_previous_source_rejected","test_same_timestamp_tiebreak_by_source_id_desc"].every(t=>d.source_tests.includes(t)),true);
 add("S22","H1 classified write and H2/H3 existing compatibility",by("H1").transaction==="LEGACY_SOURCE_WRITE_UNRESOLVED"&&!by("H1").read_only&&by("H2").read_only&&by("H3").read_only,true);
 add("S23","H2/H3 deliberately lack new UI screen but actual consumer",["H2","H3"].every(id=>by(id).design_consumers.length===0&&!!by(id).consumer_reason),true);
 add("S24","every other route consumed in planned screen or panel",route.filter(x=>!["H2","H3"].includes(x.id)&&!x.design_consumers.length).map(x=>x.id),[]);
 const save=by("A11").team_original.requestBody.content["application/json"].schema;
 add("S25","save_token actual string 1..64 and no edit_id in legacy save", [save.properties.save_token.type,save.properties.save_token.minLength,save.properties.save_token.maxLength,Object.hasOwn(save.properties,"edit_id")],["string",1,64,false]);
 add("S26","legacy commit closed no edit_id",Object.hasOwn(by("A12").team_original.requestBody.content["application/json"].schema.properties,"edit_id"),false);
 const exp=o.components.schemas.ExpiredReceipt;
 add("S27","410 no lesson_id exact 3 kinds", [Object.hasOwn(exp.properties,"lesson_id"),exp.additionalProperties,exp.properties.kind.enum], [false,false,["lesson.draft","lesson.commit","lesson.retire"]]);
 add("S28","409 stale response required conflict and has_open_draft",o.components.schemas.Problem.allOf.find(x=>x.if.properties?.code?.const==="STALE_REVISION").then.required,["conflicts","has_open_draft"]);
 add("S29","legacy A17 lacks FAILED",Object.hasOwn(o.components.schemas.LessonRegistrationSummary.properties.summary.properties.verdict_counts.properties,"failed"),false);
 add("S30","legacy RegisteredTarget single provenance",["registration_id","lesson_revision","confirmed_at"].every(x=>o.components.schemas.RegisteredTarget.required.includes(x)),true);
 add("S31","legacy Snapshot missing delete / withdraw",o.components.schemas.Snapshot.properties.effect_kind.enum.some(x=>["deleted","withdrawn"].includes(x)),false);
 add("S32","pinned H8 progress mismatch established",s.Progress.required,["step_index","step_count","confirmed_steps"]);
 add("S33","pinned coordinator vs web progress mismatch established",d.coordinator.includes('"confirmed_steps"')&&d.web.includes("progress.completed_steps")&&d.web.includes("progress.total_steps"),true);
 add("S34","H6 route mismatch established",d.server.includes('/v1/registrations/{id}/authentication')&&d.web.includes('/auth/open'),true);
 add("S35","discovery purpose corrected",by("A22").input_candidate.find(x=>x.name==="query").sample.purpose,"DISCOVERY");
 add("S36","account link identity scope not forced target",Object.hasOwn(by("A20").input_candidate.find(x=>x.name==="identity_scope").sample,"target_id"),false);
 add("S37","A15 US47 link excluded after overlay",by("A15").stories.includes("US47"),false);
 add("S38","A32 legacy query has no purpose/effect",by("A32").team_original.parameters.map(x=>x.name),["target_id"]);
 add("S39","A18 legacy query not include_evidence",by("A18").team_original.parameters.map(x=>x.name),["lesson_id"]);
 add("S40","A17 legacy query not page",by("A17").team_original.parameters.map(x=>x.name),["lesson_id"]);
 add("S41","legacy and new status non-adoption and actual hold",L.status==="bounded_full_route_review_candidate_not_adopted"&&L.goal_contract.goals.every(x=>x.execution_permission==="unconfirmed_do_not_execute"),true);
 // Focused contract model: exact legacy source save/read compatibility and state projections, not product execution.
 const str=(x,min=1,max=Infinity)=>typeof x==="string"&&x.length>=min&&x.length<=max, int=x=>Number.isSafeInteger(x)&&x>=0, keys=(x,allowed,required)=>x&&typeof x==="object"&&!Array.isArray(x)&&Object.keys(x).every(k=>allowed.includes(k))&&required.every(k=>Object.hasOwn(x,k));
 function saveInput(x){return !!(keys(x,Object.keys(save.properties),save.required)&&int(x.base_revision)&&int(x.draft_generation)&&x.content&&typeof x.content==="object"&&!Array.isArray(x.content)&&(!Object.hasOwn(x,"save_token")||str(x.save_token,1,64)))}
 const good={base_revision:0,draft_generation:0,content:{},save_token:"non-uuid-save-token"};
 add("T01","opaque token passes selected type guard",saveInput(good),true);
 for(const [id,x] of [["T02",{...good,save_token:"x".repeat(65)}],["T03",{...good,save_token:123}],["T04",{...good,draft_generation:"0"}],["T05",{...good,edit_id:"new"}],["T06",{...good,base_revision:-1}],["T07",{...good,content:[]}],["T08",{...good,save_token:null}]])add(id,"invalid legacy save rejected by selected guard",saveInput(x),false);
 function oldProvenance(facts){if(!facts.length)return "EMPTY";const keys=["registration_id","lesson_revision","confirmed_at"];if(facts.some(f=>keys.some(k=>!Object.hasOwn(f,k))))return "UNREPRESENTABLE";return facts.every(f=>keys.every(k=>f[k]===facts[0][k]))?"LOSSLESS_PROVENANCE_ONLY":"UNREPRESENTABLE"}
 const a1={registration_id:"r1",lesson_revision:1,confirmed_at:"2026-12-01T01:00:00Z"},a2={registration_id:"r2",lesson_revision:2,confirmed_at:"2026-12-01T02:00:00Z"};
 add("T09","mixed current facts cannot invent one legacy provenance",oldProvenance([a1,a2]),"UNREPRESENTABLE");
 add("T10","missing provenance not inferred",oldProvenance([{}]),"UNREPRESENTABLE");
 add("T11","same provenance necessary but not sufficient for full projection",oldProvenance([a1,a1]),"LOSSLESS_PROVENANCE_ONLY");
 function oldVerdict(v){return ["CONFIRMED","UNKNOWN","NOT_REACHED"].includes(v)?v.toLowerCase():"UNREPRESENTABLE"}
 add("T12","FAILED not projected as not reached",oldVerdict("FAILED"),"UNREPRESENTABLE");
 function progressCompat(p){return !!(keys(p,Object.keys(s.Progress.properties),s.Progress.required)&&int(p.step_index)&&int(p.step_count)&&p.step_count>0&&Array.isArray(p.confirmed_steps)&&(!Object.hasOwn(p,"current_step")||p.current_step&&typeof p.current_step==="object"))}
 add("T13","pinned progress minimal shape selected guard",progressCompat({step_index:0,step_count:3,confirmed_steps:[]}),true);
 add("T14","candidate progress not pinned legacy",progressCompat({current_step:"VERIFY",completed_steps:2,total_steps:3}),false);
 function expired(x){return !!(keys(x,Object.keys(exp.properties),exp.required)&&x.code==="COMMAND_RECEIPT_EXPIRED"&&exp.properties.kind.enum.includes(x.kind)&&str(x.message)&&str(x.expires_at))}
 const e={code:"COMMAND_RECEIPT_EXPIRED",message:"expired",kind:"lesson.commit",expires_at:"2026-12-01T01:00:00Z"};
 add("T15","existing 410 exact minimized shape",expired(e),true);
 add("T16","410 with lesson_id rejected",expired({...e,lesson_id:"L1"}),false);
 add("T17","new command kind not silently accepted",expired({...e,kind:"account.retire"}),false);
 function gate(g,request){if(!g||request.operation!==g.operation)return "BLOCK";if(request.environment==="ACTUAL")return "HOLD";if(request.environment!=="MOCK"||request.exact!==true||request.verified_scope!==true)return "BLOCK";if(g.requires_latest&&(!int(request.lesson_revision)||request.lesson_revision===0))return "BLOCK";if(g.operation==="READ")return request.explicit_read===true&&request.mutation===false?"MOCK_CANDIDATE":"BLOCK";return request.approved===true&&request.mutation===true?"MOCK_CANDIDATE":"BLOCK"}
 for(const g of L.goal_contract.goals){const req={environment:"MOCK",operation:g.operation,exact:true,verified_scope:true,...(g.requires_latest?{lesson_revision:1}:{}),...(g.operation==="READ"?{explicit_read:true,mutation:false}:{approved:true,mutation:true})};add("G-"+g.id+"-A","actual held",gate(g,{...req,environment:"ACTUAL"}),"HOLD");add("G-"+g.id+"-P","valid semantic shape only",gate(g,req),"MOCK_CANDIDATE");add("G-"+g.id+"-N","wrong op blocked",gate(g,{...req,operation:"UNDEFINED"}),"BLOCK");add("G-"+g.id+"-B","missing scope proof blocked",gate(g,{...req,verified_scope:false}),"BLOCK")}
 return out;
}
const results=verify(input,ledger);console.log(JSON.stringify({total:results.length,passed:results.filter(x=>x.pass).length,results},null,2));if(results.some(x=>!x.pass))process.exitCode=1;
