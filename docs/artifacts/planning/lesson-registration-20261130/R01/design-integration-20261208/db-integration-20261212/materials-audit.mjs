// Source checks and synthetic contract audit only.
import fs from 'node:fs';
const read=p=>JSON.parse(fs.readFileSync(new URL(p,import.meta.url),'utf8'));
function audit(schema,cross,v05,v09,v11,v16,applied){
 const cases=[],canon=x=>Array.isArray(x)?x.map(canon):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canon(x[k])])):x;
 const test=(id,actual,expected,kind="SYNTHETIC")=>cases.push({id,kind,actual,expected,pass:JSON.stringify(canon(actual))===JSON.stringify(canon(expected))});
 const defs=schema.$defs,mat=defs.Materials,svc=v16.binding.service_inventory.rows,api=v16.binding.api_inventory.rows,op=v09.schema_registry.$defs;
 const row=(a,t)=>svc.find(r=>r.action===a&&r.type===t);
 const source=(id,a,e)=>test(id,a,e,"SOURCE");
 source("URL array shape",[mat.type,mat.items.type,mat.uniqueItems],["array","string",true]);
 source("minimal material ref",Object.keys(defs.MaterialRef.properties).sort(),["role","url"]);
 source("applied uses common content",defs.Applied.properties.content.$ref,"#/$defs/Content");
 source("four referencing defs",Object.entries(defs).filter(([k,z])=>Object.values(z.properties??{}).some(x=>JSON.stringify(x).includes("#/$defs/MaterialRef"))).map(([k])=>k).sort(),["Credential","CurriculumItem","Lesson","Profile"]);
 source("observed material mappings",cross.mapping.filter(x=>x.paths.some(p=>p.includes("material_refs"))).length,11);
 source("stage role on both saves",["SAVE_DRAFT","CONFIRM_LESSON"].every(a=>row(a,"TASK").record_refs.roles.some(r=>r.role==="staged_material")),true);
 source("attached URLs retained",["SAVE_DRAFT","CONFIRM_LESSON"].every(a=>row(a,"END").result_fields.includes("attached_urls")),true);
 source("reservation before file write",v11.material_resolution.rule.includes("no file write without durable identity"),true);
 source("reserved_url in save TASK",row("SAVE_MATERIAL","TASK").data_fields,["reserved_url"]);
 source("storage state and placement distinct",["storage_state","placement"].every(x=>row("SAVE_MATERIAL","END").result_fields.includes(x)),true);
 source("V16 success removal projection",v16.replace_schema_defs.END_REMOVE_MATERIAL.oneOf[0].properties.result.required,["removal_kind"]);
 source("non-success independent changed retained",v16.replace_schema_defs.END_REMOVE_MATERIAL.oneOf.slice(1).every(x=>Object.hasOwn(x.properties.result.properties,"changed")),true);
 source("dispose exact resource",op.TASK_DISPOSE_MATERIAL.required.slice().sort(),["lesson_id","url"]);
 source("physical disposal policy hold",row("DISPOSE_MATERIAL","TASK").record_refs.roles.some(x=>x.role==="cleanup_basis"&&x.condition.includes("HOLD")),true);
 source("Q42 stage abandonment exact prior ref",v05.operations.find(x=>x.id==="Q42@1.REQUEST").ref_rules.roles.some(x=>x.role==="staged_material"),true);
 source("Q42 API binding open",api.find(x=>x.action==="REMOVE_MATERIAL").recording_binding_status,"UPSTREAM_INPUT_OR_BINDING_OPEN");
 source("REMOVE TASK no independent stage role",row("REMOVE_MATERIAL","TASK").record_refs.roles.length,0);
 source("immutable approval source E05",v16.retained_exceptions.some(x=>x.id==="E05"&&x.check.includes("Digest alone")),true);
 source("applied common excludes uncertain facts",applied.includes("충돌·미확인·의미 불일치는 제외"),true);
 const U="https://storage.example.invalid/material/1",W="https://storage.example.invalid/material/2",Z="https://storage.example.invalid/material/3",rx=new RegExp(mat.items.pattern);
 test("URL syntax accepts stable-looking locator",rx.test(U),true);
 test("HTTP and fragments rejected",[rx.test("http://storage.example.invalid/material/1"),rx.test(U+"#x")],[false,false]);
 test("regex cannot enforce origin/userinfo/bearer",[rx.test("https://external.example.invalid/file"),rx.test("https://name:secret@storage.example.invalid/file"),rx.test(U+"?token=synthetic")],[true,true,true]);
 test("regex accepts invalid authority placeholder",rx.test("https://?"),true);
 // All records below are synthetic resolved views, not new database fields.
 const reg={[U]:{owner:7,lesson:"L",immutable:true,nonBearer:true,exists:true},[W]:{owner:7,lesson:"L",immutable:true,nonBearer:true,exists:true},[Z]:{owner:8,lesson:"L2",immutable:true,nonBearer:true,exists:true}};
 function owned(url,r=reg){const x=r[url];return !!x&&x.owner===7&&x.lesson==="L"&&x.immutable&&x.nonBearer&&x.exists;}
 function add(list,url,r=reg){return !owned(url,r)?"DENY":list.includes(url)?list:[...list,url];}
 test("owned stable URL attaches",add([],U),[U]);test("unregistered external URL",add([],"https://external.example.invalid/file"),"DENY");test("foreign owner",add([],Z),"DENY");
 for(const [name,patch] of [["wrong lesson",{lesson:"other"}],["mutable",{immutable:false}],["bearer",{nonBearer:false}],["absent file",{exists:false}]])test(name,add([],U,{[U]:{...reg[U],...patch}}),"DENY");
 test("duplicate exact attachment no-op",add([U],U),[U]);test("replacement creates new URL",add([U],W),[U,W]);
 const role=url=>({url,role:"synthetic"});
 function refs(c){const out=[];function visit(s,x){if(s==null||x==null)return;if(s.$ref==="#/$defs/MaterialRef"){if(typeof x.url==="string")out.push(x.url);return;}if(s.$ref)s=defs[s.$ref.split("/").pop()];if(Array.isArray(x)&&s.items)x.forEach(y=>visit(s.items,y));else if(typeof x==="object"&&!Array.isArray(x))for(const [k,z] of Object.entries(s.properties??{}))if(Object.hasOwn(x,k))visit(z,x[k]);}visit(defs.Content,c);return out;}
 const nested={profile:{material_refs:[role(U)],credentials:[{type:"career",description:"x",material_refs:[role(W)]}]},lesson:{material_refs:[role(U)],curriculum:{stages:[{title:"x",material_refs:[role(W)]}]},options:[{curriculum:{sessions:[{description:"x",material_refs:[role(Z)]}]}}]}};
 test("all nested references (order independent, multiplicity retained)",refs(nested).sort(),[U,W,U,W,Z].sort());
 function member(c,list){return refs(c).every(u=>list.includes(u)&&owned(u));}
 test("missing membership",member({lesson:{material_refs:[role(W)]}},[U]),false);test("listed foreign asset denied",member({lesson:{material_refs:[role(Z)]}},[Z]),false);test("valid reference",member({lesson:{material_refs:[role(U)]}},[U]),true);test("same asset different role",member({lesson:{material_refs:[role(U),{url:U,role:"different"}]}},[U]),true);
 function impact(url,s){const use=[...[s.draft,s.latest,s.applied?.content].flatMap(refs),...(s.relationUses??[]),...(s.reviewUses??[]),...(s.admissionUses??[]),...(s.openUses??[]),...(s.embeddedUses??[])];return use.includes(url)?"PROTECTED":s.complete!==true?"UNKNOWN":"CLEAR";}
 function remove(url,s){if(!s.owned)return "RIGHTS";const i=impact(url,s);if(i!=="CLEAR")return i;if(s.stage==="LIVE"&&!s.attached)return s.exactStage?"STAGED":"STAGE_REF_REQUIRED";if(s.stage==="CONSUMED"&&s.stagedRequest)return "ATTACHED_REQUEST_REQUIRED";if(s.attached)return "ATTACHED";return s.absenceConfirmed?"ALREADY_ABSENT":"UNKNOWN";}
 const good={owned:true,complete:true,attached:true},content={lesson:{material_refs:[role(U)]}};
 for(const [name,patch,expect] of [
 ["draft reference",{draft:content},"PROTECTED"],["latest reference",{latest:content},"PROTECTED"],["applied common",{applied:{content}},"PROTECTED"],["per-target applied dependency absent from common",{applied:{content:{}},relationUses:[U]},"PROTECTED"],["unresolved relation proof",{applied:{content:{}},complete:false},"UNKNOWN"],["live reviewed input",{reviewUses:[U]},"PROTECTED"],["accepted work",{admissionUses:[U]},"PROTECTED"],["open execution/storage",{openUses:[U]},"PROTECTED"],["actual embedded storage dependency",{embeddedUses:[U]},"PROTECTED"],["unresolved embedded scope",{complete:false},"UNKNOWN"],["non-live historical evidence alone",{historicalUses:[U]},"ATTACHED"],["unreferenced attached URL",{},"ATTACHED"],["wrong owner",{owned:false,attached:false,absenceConfirmed:true},"RIGHTS"],["confirmed same-owner absence",{attached:false,absenceConfirmed:true},"ALREADY_ABSENT"],["live stage requires exact ref",{attached:false,stage:"LIVE"},"STAGE_REF_REQUIRED"],["exact stage abandonment",{attached:false,stage:"LIVE",exactStage:true},"STAGED"],["consumed stage requires attached removal",{stage:"CONSUMED",stagedRequest:true},"ATTACHED_REQUEST_REQUIRED"]])test(name,remove(U,{...good,...patch}),expect);
 const stage={owner:7,lesson:"L",url:U,state:"LIVE"},scope={owner:7,lesson:"L",url:U,exact:true,stored:true,commit:true};
 function consume(s,c){return c.exact&&s.owner===c.owner&&s.lesson===c.lesson&&s.url===c.url&&s.state==="LIVE"&&c.stored&&c.commit?"CONSUMED":"REJECT";}
 test("first valid consumption",consume(stage,scope),"CONSUMED");test("other lesson stage",consume(stage,{...scope,lesson:"other"}),"REJECT");test("abandoned stage",consume({...stage,state:"ABANDONED"},scope),"REJECT");test("consumed stage",consume({...stage,state:"CONSUMED"},scope),"REJECT");test("DB rollback no stage consumption",consume(stage,{...scope,commit:false}),"REJECT");
 function save(s){if(!s.reserved&&s.write!=="NOT_ATTEMPTED")return "INVALID_HANDOFF";if(s.write==="UNKNOWN")return {storage_state:"UNKNOWN"};if(s.write==="NOT_STORED"||s.write==="NOT_ATTEMPTED")return {storage_state:"NOT_STORED"};if(s.commit==="UNKNOWN")return "RECONCILE_NO_SPECULATIVE_END";if(s.commit==="FAILED")return {storage_state:"STORED"};return {storage_state:"STORED",placement:s.existing?"ATTACHED":"STAGED"};}
 test("write without reservation",save({reserved:false,write:"STORED",commit:"OK"}),"INVALID_HANDOFF");test("storage confirmed DB failure",save({reserved:true,write:"STORED",commit:"FAILED"}),{storage_state:"STORED"});test("uncertain DB commit",save({reserved:true,write:"STORED",commit:"UNKNOWN"}),"RECONCILE_NO_SPECULATIVE_END");test("new lesson staged",save({reserved:true,write:"STORED",commit:"OK",existing:false}),{storage_state:"STORED",placement:"STAGED"});test("existing lesson attached",save({reserved:true,write:"STORED",commit:"OK",existing:true}),{storage_state:"STORED",placement:"ATTACHED"});test("storage unknown",save({reserved:true,write:"UNKNOWN"}),{storage_state:"UNKNOWN"});
 function dispose(s){if(s.policy!=="AUTHORIZED")return "HOLD";if(!s.exactBasis||!s.exclusiveGate||!s.fenced)return "UNKNOWN";if(s.attached||s.stage==="LIVE"||s.openStorage)return "PROTECTED";const i=impact(U,s);return i==="CLEAR"?"ELIGIBLE_NOT_EXECUTED":i;}
 const clear={policy:"AUTHORIZED",exactBasis:true,exclusiveGate:true,fenced:true,complete:true};
 for(const [name,patch,expect] of [["H04 physical purge hold",{policy:"H04"},"HOLD"],["attached protects",{attached:true},"PROTECTED"],["live stage protects",{stage:"LIVE"},"PROTECTED"],["unfinished storage protects",{openStorage:true},"PROTECTED"],["no exclusive gate",{exclusiveGate:false},"UNKNOWN"],["no exact cleanup basis",{exactBasis:false},"UNKNOWN"],["current relation use",{relationUses:[U]},"PROTECTED"],["future eligible only",{},"ELIGIBLE_NOT_EXECUTED"]])test(name,dispose({...clear,...patch}),expect);
 return {counts:{total:cases.length,passed:cases.filter(c=>c.pass).length,failed:cases.filter(c=>!c.pass).length,source:cases.filter(c=>c.kind==="SOURCE").length,synthetic:cases.filter(c=>c.kind==="SYNTHETIC").length},cases};
}
const r=audit(read('./lesson-content-v02/json-values.schema.json'),read('./lesson-content-v02/field-crosswalk.json'),read('../db-operations-review-v05.json'),read('../operations-review-v09.json'),read('../operations-data-contract-v11.json'),read('../operations-recording-contract-v16.json'),fs.readFileSync(new URL('./applied-review-20261212.md',import.meta.url),'utf8'));
console.log(JSON.stringify(r,null,2));
if(r.counts.failed)process.exitCode=1;
