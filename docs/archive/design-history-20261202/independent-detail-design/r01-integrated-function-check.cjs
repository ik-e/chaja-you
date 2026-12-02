// Exact source pins. Selected JS shape/business guard model only; no DB/HTTP/native execution.
const fs=require('fs'),cp=require('child_process'),path=require('path');const read=n=>JSON.parse(fs.readFileSync(path.join(__dirname,n),'utf8'));const a=read('r01-integrated-function-contract-v01.json'),schema=read('r01-integrated-function-schema-v01.json');const d=Object.fromEntries(Object.entries(a.sources).map(([k,x])=>{const p=x.ref+':'+x.path;if(cp.execFileSync('git',['rev-parse',p],{encoding:'utf8'}).trim()!==x.blob)throw Error('pin mismatch '+k);const raw=cp.execFileSync('git',['show',p],{encoding:'utf8',maxBuffer:20*1024*1024});return [k,k==='readme'?raw:JSON.parse(raw)]}));
function verify(d,schema,artifact){
const rows=[],add=(id,group,description,ok)=>rows.push({id,group,description,pass:!!ok}),def=schema.$defs,by=(a,id)=>a.find(x=>x.id===id),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),obj=v=>v!==null&&typeof v==="object"&&!Array.isArray(v),own=(o,k)=>Object.hasOwn(o,k);
function valid(v,s){if(!s||Object.keys(s).length===0)return true;if(s.$ref)return valid(v,def[s.$ref.split("/").pop()]);if(own(s,"const")&&!eq(v,s.const))return false;if(s.enum&&!s.enum.some(x=>eq(x,v)))return false;
if(s.type==="object"&&!obj(v)||s.type==="array"&&!Array.isArray(v)||s.type==="string"&&typeof v!=="string"||s.type==="boolean"&&typeof v!=="boolean"||s.type==="integer"&&!Number.isSafeInteger(v))return false;
if(typeof v==="string"){if(s.minLength!==undefined&&[...v].length<s.minLength||s.maxLength!==undefined&&[...v].length>s.maxLength||s.pattern&&!new RegExp(s.pattern).test(v)||s.format==="date-time"&&(!/T.*(?:Z|[+-]\d\d:\d\d)$/.test(v)||!Number.isFinite(Date.parse(v))))return false}
if(typeof v==="number"&&(s.minimum!==undefined&&v<s.minimum||s.maximum!==undefined&&v>s.maximum))return false;
if(Array.isArray(v)){if(s.minItems!==undefined&&v.length<s.minItems||s.maxItems!==undefined&&v.length>s.maxItems||s.uniqueItems&&new Set(v.map(x=>JSON.stringify(x))).size!==v.length||s.items&&!v.every(x=>valid(x,s.items)))return false}
if(obj(v)){if(s.required&&!s.required.every(k=>own(v,k)))return false;for(const [k,x] of Object.entries(v)){if(s.properties&&own(s.properties,k)){if(!valid(x,s.properties[k]))return false}else if(s.additionalProperties===false)return false;else if(obj(s.additionalProperties)&&!valid(x,s.additionalProperties))return false}}
if(s.allOf&&!s.allOf.every(x=>valid(v,x))||s.anyOf&&!s.anyOf.some(x=>valid(v,x))||s.oneOf&&s.oneOf.filter(x=>valid(v,x)).length!==1||s.not&&valid(v,s.not))return false;
if(s.if){const branch=valid(v,s.if)?s.then:s.else;if(branch&&!valid(v,branch))return false}return true}
const v=(name,x)=>valid(x,def[name]),uuid=n=>"00000000-0000-4000-8000-"+String(n).padStart(12,"0"),t="2026-12-02T00:00:00Z",digest="a".repeat(64),id=uuid(1),work=uuid(2),goal=uuid(3),effect=uuid(4),target=uuid(5),binding=uuid(6),query=uuid(7),anchor=uuid(8);
const groups={stories:new Set(d.trace.api_stories.map(x=>x.id)),actions:new Set(d.service.actions.map(x=>x.id)),objects:new Set(d.service.objects.map(x=>x.id)),screens:new Set([...d.ui.screens,...d.ui.shared_panels].map(x=>x.id)),journeys:new Set(d.ui.journeys.map(x=>x.id)),routes:new Set([...d.api.routes.map(x=>x.id),"A35"]),components:new Set(d.arch.components.map(x=>x.id)),ports:new Set(d.arch.ports.map(x=>x.id)),external:new Set(d.external.interfaces.map(x=>x.id)),transactions:new Set(d.physical.transactions.map(x=>x.id)),interfaces:new Set(d.baseline.interfaces.map(x=>x.id)),metrics:new Set(d.ops.metric_trace.map(x=>x.id)),features:new Set(d.audit.feature_trace.map(x=>x.id)),types:new Set(Object.keys(def))};
for(const c of artifact.contracts)for(const [k,ids] of Object.entries(groups))for(const x of c[k]??[])add(c.id+"-"+k+"-"+x,"trace",k+" reference exists in pinned source / candidate schema",ids.has(x));
function refs(s,a=[]){if(s&&typeof s==="object"){if(s.$ref)a.push(s.$ref.split("/").pop());for(const x of Object.values(s))if(typeof x==="object")refs(x,a)}return a}
add("X01","trace","all named JSON Schema refs resolve",refs(schema).every(x=>own(def,x)));
add("X02","trace","ST04/ST05/ST06 values match exact common axes",["QueryOutcome","Applicability","Presence"].every((n,i)=>eq(def[n].enum,d.state.by_axis.find(x=>x.axis===["ST04","ST05","ST06"][i]).values)));
add("X03","trace","legacy H1~H9 pinned routes untouched by candidate selection",d.api.routes.filter(x=>/^H[1-9]$/.test(x.id)).every(x=>x.status==="PRESERVE_PINNED_WIRE"&&x.pinned));
add("X04","trace","all 34 actual goals and 8 supplemental held",d.api.goal_contract.goals.length===34&&d.api.goal_contract.goals.every(x=>x.actual==="HOLD")&&d.api.goal_contract.supplemental.length===8&&d.api.goal_contract.supplemental.every(x=>x.activation==="HOLD"));
add("X05","trace","no new storage relation; per-lesson three copies maintained",d.physical.relations.preferred_candidate===10&&artifact.changes.storage.every(x=>x.operation!=="new table")&&eq(d.db.schemas.lesson_copies.fields.map(f=>f.name),["DRAFT","LATEST","APPLIED"]));
add("X06","trace","new candidate A35 is not in pinned legacy/API route set",!d.api.routes.some(x=>x.id==="A35")&&artifact.changes.api.find(x=>x.id==="A35").consumers[0]==="UI04");
add("X07","trace","each shared contract has provider/consumer flow and linked IF",artifact.contracts.every(x=>x.steps.every(a=>a.length===4)&&x.interfaces.length>0&&x.types.every(n=>def[n])));
add("X08","trace","api/ui/storage candidate type references resolve",artifact.changes.storage.every(x=>def[x.ref])&&artifact.changes.ui.every(x=>x.uses.every(k=>def[k]))&&artifact.changes.api.filter(x=>["A35","A17","A18","A32"].includes(x.id)).every(x=>def[x.output]));
// selected pure cross-boundary model, never external provider.
const stReq={input_token:"edit-1",raw_text:"보컬 레슨",material_ids:[]},candidate={field_key:"lesson.title",value:"보컬 레슨",origins:[{kind:"TEXT",start:0,end:5}]},response={input_token:"edit-1",input_digest:digest,candidates:[candidate],issues:[]};
const authorizedMaterial=new Set([id]);
const validateIntake=x=>v("StructureRequest",x)&&(x.raw_text.trim().length>0||x.material_ids.length>0)&&x.material_ids.every(k=>authorizedMaterial.has(k));
const suggest=(x,y,currentDigest)=>validateIntake(x)&&v("StructureResponse",y)&&x.input_token===y.input_token&&y.input_digest===currentDigest&&new Set(y.candidates.map(z=>z.field_key)).size===y.candidates.length&&y.candidates.every(z=>z.origins.every(o=>o.kind==="TEXT"?o.start<o.end&&o.end<=[...x.raw_text].length:x.material_ids.includes(o.material_id)&&authorizedMaterial.has(o.material_id)));
const beforeLesson={DRAFT:{common:{}},LATEST:null},choose=(state,x,y,dig,selected)=>{if(!suggest(x,y,dig))return state;return {...state,DRAFT:{common:Object.fromEntries(y.candidates.filter(k=>selected.includes(k.field_key)).map(k=>[k.field_key,{presence:"VALUE",value:k.value}]))}}};
add("S01","FC01","no platform, lesson, source or work required; valid suggestion",suggest(stReq,response,digest));
add("S02","FC01","empty/whitespace-only request fails business guard",!validateIntake({...stReq,raw_text:" "}));
add("S03","FC01","foreign material rejected",!validateIntake({...stReq,material_ids:[uuid(99)]}));
add("S04","FC01","platform selection not required nor accepted in candidate shape",!v("StructureRequest",{...stReq,platform_id:"PL01"}));
add("S05","FC01","model title wrong type rejected",!suggest(stReq,{...response,candidates:[{...candidate,value:42}]},digest));
add("S06","FC01","unknown field rejected",!suggest(stReq,{...response,candidates:[{...candidate,field_key:"invented"}]},digest));
add("S07","FC01","invalid source span rejected",!suggest(stReq,{...response,candidates:[{...candidate,origins:[{kind:"TEXT",start:0,end:999}]}]},digest));
add("S08","FC01","stale token or digest rejected",!suggest({...stReq,input_token:"edit-2"},response,digest)&&!suggest(stReq,response,"b".repeat(64)));
add("S09","FC01","duplicate candidate field conflict not auto selected",!suggest(stReq,{...response,candidates:[candidate,{...candidate,value:"different"}]},digest));
add("S10","FC01","suggestion does not auto write DRAFT or LATEST",eq(choose(beforeLesson,stReq,response,digest,[]),beforeLesson));
const selected=choose(beforeLesson,stReq,response,digest,["lesson.title"]);
add("S11","FC01","only explicit selection changes local draft; LATEST unchanged",selected.DRAFT.common["lesson.title"].value==="보컬 레슨"&&selected.LATEST===null);
const saved={...selected,LATEST:JSON.parse(JSON.stringify(selected.DRAFT))},prepare=(s,p)=>s.LATEST?{platform:p,title:s.LATEST.common["lesson.title"].value}:null;
add("S12","FC01","two goals reuse one saved common value",prepare(saved,"PL01").title===prepare(saved,"PL03").title&&prepare(selected,"PL01")===null);
add("S13","FC01","error result retains current user input and no automatic selection",eq(choose(selected,stReq,{...response,candidates:[],issues:[{code:"MODEL_UNAVAILABLE"}]},"b".repeat(64),[]),selected));
const prior={kind:"CANONICAL",work_id:work,goal_id:goal,effect_id:effect},status={purpose:"STATUS",route:"MANAGEMENT",paths:["/listing/title"]},ef={...status,purpose:"EFFECT",prior_effect:prior},dis={...status,purpose:"DISCOVERY"},registered=new Map([[JSON.stringify(prior),{owner:"owner-a",environment:"MOCK",target_id:target,paths:["/listing/title"]}],[JSON.stringify({...prior,effect_id:uuid(14)}),{owner:"owner-a",environment:"MOCK",target_id:target,paths:["/listing/title"]}]]);
const admit=(req,mode,scope)=>{if(!v("QueryRequest",req)||req.query.paths.join("\0")!==[...req.query.paths].sort().join("\0"))return false;if(mode==="SUPPORT"&&req.query.purpose!=="DISCOVERY"||mode==="ACCEPTED"&&req.query.purpose==="DISCOVERY")return false;if(scope.environment!=="MOCK"||scope.allowed!==true)return false;if(req.query.purpose==="EFFECT"){const p=registered.get(JSON.stringify(req.query.prior_effect));if(!p||p.owner!==scope.owner||p.environment!==scope.environment||p.target_id!==req.target_id||!req.query.paths.every(x=>p.paths.includes(x)))return false}return true};
const scope={owner:"owner-a",environment:"MOCK",allowed:true},req=q=>({query:q,target_id:target});
add("Q01","FC02","status and exact separate effects and discovery survive canonical shape",new Set([status,ef,{...ef,prior_effect:{...prior,effect_id:uuid(14)}},dis].map(x=>JSON.stringify(x))).size===4&&[status,ef,dis].every(x=>v("QuerySpec",x)));
add("Q02","FC02","EFFECT missing prior rejected",!v("QuerySpec",{...status,purpose:"EFFECT"}));
add("Q03","FC02","STATUS cannot carry prior effect",!v("QuerySpec",{...status,prior_effect:prior}));
add("Q04","FC02","no generic target-free query",!v("QueryRequest",{query:status}));
add("Q05","FC02","explicit collection discovery allowed shape",v("QueryRequest",{query:{...dis,collection_key:"verified-list"}}));
add("Q06","FC02","duplicate paths rejected",!v("QuerySpec",{...status,paths:["/a","/a"]}));
add("Q07","FC02","noncanonical pointer rejected",!v("QuerySpec",{...status,paths:["/a~9"]}));
add("Q08","FC02","stored INTERNAL route not new external query",!v("QuerySpec",{...status,route:"INTERNAL"}));
add("Q09","FC02","exact admitted STATUS/EFFECT, discovery only support",admit(req(status),"ACCEPTED",scope)&&admit(req(ef),"ACCEPTED",scope)&&admit(req(dis),"SUPPORT",scope)&&!admit(req(dis),"ACCEPTED",scope));
add("Q10","FC02","foreign owner prior effect rejects",!admit(req(ef),"ACCEPTED",{...scope,owner:"other"}));
add("Q11","FC02","different target rejects prior effect scope",!admit({...req(ef),target_id:uuid(99)},"ACCEPTED",scope));
add("Q12","FC02","wrong prior effect/expanded path rejects",!admit(req({...ef,prior_effect:{...prior,effect_id:uuid(99)}}),"ACCEPTED",scope)&&!admit(req({...ef,paths:["/listing/title","/other"]}),"ACCEPTED",scope));
add("Q13","FC02","actual permission remains held, blocked access rejects",!admit(req(ef),"ACCEPTED",{...scope,environment:"ACTUAL"})&&!admit(req(ef),"ACCEPTED",{...scope,allowed:false}));
add("Q14","FC02","opaque legacy identity preserved, no UUID cast",v("PriorEffect",{kind:"LEGACY",registration_id:"old-registration-a",effect_id:"old-effect-a"}));
const receipt={query_ref:query,purpose:"STATUS",query_outcome:"RETURNED",environment:"MOCK",occurred_at:t},fact={path:"/listing/title",field_key:"obs.title",applicability:"APPLICABLE",verdict:"PRESENT",value:"보컬 레슨",qualified:true,evidence_refs:[uuid(9)]},ob={receipt,target_id:target,facts:[fact],access:{availability:"USABLE",access_id:id,generation:1}};
for(const q of def.QueryOutcome.enum)add("Q15-"+q,"FC02","all exact ST04 states shape",v("QueryReceipt",{...receipt,query_outcome:q}));
add("Q16","FC02","NOT_CHECKED not query outcome",!v("QueryReceipt",{...receipt,query_outcome:"NOT_CHECKED"}));
add("Q17","FC02","qualified PRESENT exact typed value",v("ObservationProjection",ob));
const {value,...novalue}=fact;
add("Q18","FC02","PRESENT missing value rejects",!v("ObservationFact",novalue));
add("Q19","FC02","PRESENT unqualified or wrong type rejects",!v("ObservationFact",{...fact,qualified:false})&&!v("ObservationFact",{...fact,value:0}));
add("Q20","FC02","not-applicable PRESENT rejects",!v("ObservationFact",{...fact,applicability:"NOT_APPLICABLE"}));
add("Q21","FC02","ABSENT cannot carry a value, verified absence valid",!v("ObservationFact",{...fact,verdict:"ABSENT"})&&v("ObservationFact",{...novalue,verdict:"ABSENT"}));
add("Q22","FC02","nonreturned query cannot create confirmed fact",!v("ObservationProjection",{...ob,receipt:{...receipt,query_outcome:"BLOCKED"}}));
const blocked={...ob,receipt:{...receipt,query_outcome:"BLOCKED"},facts:[{...novalue,verdict:"NOT_CHECKED",applicability:"UNKNOWN",qualified:false,evidence_refs:[]}],access:{availability:"UNUSABLE"}};
add("Q23","FC02","blocked query and unchecked fact distinct",v("ObservationProjection",blocked));
const effectView={...blocked,receipt:{...blocked.receipt,purpose:"EFFECT"},prior_effect:prior,effect:{prior_effect:prior,verdict:"CONFIRMED",proof_refs:[uuid(9)]}};
add("Q24","FC02","current access blocked does not erase prior confirmed effect",v("ObservationProjection",effectView)&&effectView.effect.verdict==="CONFIRMED");
add("Q25","FC02","effect view requires explicit prior/effect axis",!v("ObservationProjection",{...blocked,receipt:{...blocked.receipt,purpose:"EFFECT"}}));
const registry=new Map([[uuid(9),{query_ref:query,target_id:target,owner:"owner-a",environment:"MOCK",binding,path:fact.path,field:fact.field_key,qualified:true}]]);
const apply=(previous,ob,b)=>{if(!v("ObservationProjection",ob)||ob.receipt.query_outcome!=="RETURNED"||ob.receipt.environment!=="MOCK")return previous;const f=ob.facts[0],proof=registry.get(f.evidence_refs[0]);if(!proof||!proof.qualified||proof.query_ref!==ob.receipt.query_ref||proof.target_id!==ob.target_id||proof.owner!=="owner-a"||proof.binding!==b||proof.environment!==ob.receipt.environment||proof.field!==f.field_key||proof.path!==f.path)return previous;return f.verdict==="PRESENT"?{value:f.value,anchor}:f.verdict==="ABSENT"?{absent:true,anchor}:previous};
const previous={value:"old",anchor:uuid(15)};
add("Q26","FC02","selected exact proof updates only eligible fact",eq(apply(previous,ob,binding),{value:"보컬 레슨",anchor}));
add("Q27","FC02","blocked, wrong binding or forged proof retain previous",eq(apply(previous,blocked,binding),previous)&&eq(apply(previous,ob,uuid(99)),previous)&&eq(apply(previous,{...ob,facts:[{...fact,evidence_refs:[uuid(99)]}]},binding),previous));
const confirmed={path:fact.path,field_key:fact.field_key,verdict:"PRESENT",value:"old",confirmed_at:t,anchor_ref:anchor};
const planned={field_key:"lesson.title",path:fact.path,presence:"VALUE",value:"new"},comparison={after:planned,before:confirmed,change:"DIFFERENT",comparison_rule_ref:"title-exact-v1"};
const compare=(a,b,rule)=>{if(!v("PlannedValue",a)||!b||!v("ConfirmedFact",b)||a.path!==b.path||a.field_key!=="lesson.title"||b.field_key!=="obs.title"||rule!=="title-exact-v1"||a.presence!=="VALUE"||b.verdict!=="PRESENT")return {after:a,...(b&&v("ConfirmedFact",b)?{before:b}:{}),change:"UNKNOWN",reason_code:"NOT_COMPARABLE"};return {after:a,before:b,change:eq(a.value,b.value)?"SAME":"DIFFERENT",comparison_rule_ref:rule}};
add("C01","FC03","known comparable fields only",eq(compare(planned,confirmed,"title-exact-v1"),comparison)&&v("ComparisonItem",comparison));
add("C02","FC03","unknown prior not fake absent",v("ComparisonItem",compare(planned,null,"title-exact-v1"))&&compare(planned,null,"title-exact-v1").change==="UNKNOWN");
add("C03","FC03","unknown rule/unit not auto compare",compare(planned,confirmed,"unverified-price-rule").change==="UNKNOWN");
add("C04","FC03","CLEAR not proof of external absence",compare({field_key:"lesson.title",path:fact.path,presence:"CLEAR"},confirmed,"title-exact-v1").change==="UNKNOWN");
add("C05","FC03","SAME/DIFFERENT needs prior and rule",!v("ComparisonItem",{after:planned,change:"SAME"}));
add("C06","FC03","no duplicate comparison store; exact review context shape",v("ComparisonProjection",{prep_token:uuid(21),target_id:target,binding_token:binding,items:[comparison],shared_impact_refs:[]}));
const targetView={target_id:target,platform_id:"PL01",environment:"MOCK",kind:"PRODUCT",facts:[confirmed],last_status_query:{...blocked.receipt,occurred_at:"2026-12-02T01:00:00Z"}};
add("C07","FC03","confirmed historical fact timestamp distinct from latest failed query",v("AppliedProjection",{lesson_id:id,latest_revision:2,targets:[targetView]})&&targetView.facts[0].confirmed_at!==targetView.last_status_query.occurred_at);
add("C08","FC03","invalid locator secret/query not displayable",!v("AppliedTargetView",{...targetView,locator:"https://example.invalid/lesson?token=secret"}));
add("C09","FC03","no invented locator or global confirmed timestamp",v("AppliedTargetView",targetView)&&!v("AppliedTargetView",{...targetView,confirmed_at:t}));
const items=[{work_id:work,goal_id:goal,phase:"ENDED",accepted:true,result:"FAILED"},{work_id:work,goal_id:uuid(11),phase:"EXECUTING",accepted:true,result:"UNDETERMINED"},{work_id:work,goal_id:uuid(12),phase:"ENDED",accepted:false}];
function summary(items){if(!items.every(x=>v("GoalItem",x))||new Set(items.map(x=>x.work_id+"/"+x.goal_id)).size!==items.length)return null;const ac=items.filter(x=>x.accepted),end=ac.filter(x=>x.phase==="ENDED");return {accepted_count:ac.length,running_count:ac.length-end.length,terminal_count:end.length,not_accepted_count:items.length-ac.length,all_accepted_terminal:ac.length>0&&ac.length===end.length,verdict_counts:Object.fromEntries(["CONFIRMED","FAILED","UNKNOWN","NOT_REACHED"].map(x=>[x.toLowerCase(),end.filter(y=>y.result===x).length])),items}}
const sum=summary(items);
add("C10","FC03","FAILED terminal distinct and unaccepted excluded",v("GoalSummary",sum)&&sum.verdict_counts.failed===1&&sum.terminal_count===1&&sum.not_accepted_count===1);
add("C11","FC03","unaccepted result rejected",summary([...items.slice(0,2),{...items[2],result:"NOT_REACHED"}])===null);
add("C12","FC03","duplicate goal not counted and zero accepted not all terminal",summary([...items,items[0]])===null&&summary([items[2]]).all_accepted_terminal===false);
add("C13","FC03","actual existing APPLIED only current values; projection adds not storage",d.db.schemas.applied_fact.fields.length===2&&def.ConfirmedFact.required.includes("anchor_ref"));
return rows
}
const rows=verify(d,schema,a);console.log(JSON.stringify({total:rows.length,passed:rows.filter(r=>r.pass).length,results:rows},null,2));if(rows.some(r=>!r.pass))process.exitCode=1;
