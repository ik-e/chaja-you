// Pinned design reference, not product or SQL verifier.
const fs=require("node:fs"),path=require("node:path");const read=p=>JSON.parse(fs.readFileSync(path.join(__dirname,p),"utf8"));
function verify(rows,common,d){
 const fields=new Set(d.dictionary.tables.flatMap(t=>t.fields.map(f=>t.name+"."+f.name))),roots=new Map(d.lineage.storage_roots.map(x=>[x.field,x.definition])),defs=d.exchange.$defs,ids=new Set(rows.map(x=>x.id)),routes=new Set(d.contract.routes.map(x=>x.id)),actionIds=new Set(d.actions.rows.map(x=>x.id)),errors=[],paths=[];
 function walk(schema,parts,n=0){if(!parts.length)return true;if(!schema||n>60)return false;if(schema.$ref)return walk(defs[schema.$ref.split("/").at(-1)],parts,n+1);const [h,...tail]=parts;if(schema.properties&&Object.hasOwn(schema.properties,h))return walk(schema.properties[h],tail,n+1);if(/^\{[a-z]+\}$/.test(h)){if(schema.items&&h==="{index}")return walk(schema.items,tail,n+1);if(typeof schema.additionalProperties==="object")return walk(schema.additionalProperties,tail,n+1);if(schema.patternProperties)return Object.values(schema.patternProperties).some(x=>walk(x,tail,n+1));}return ["allOf","oneOf","anyOf"].some(k=>(schema[k]??[]).some(x=>walk(x,parts,n+1)));}
 function check(x,id){const [f,...p]=x.split("/");const pass=fields.has(f)&&(!p.length||walk(defs[roots.get(f)],p));paths.push({id,path:x,pass});if(!pass)errors.push("invalid "+id+" "+x);}
 for(const b of rows){for(const k of ["reads","writes","conditional_reads","conditional_writes","insert_defaults","future_fields"])for(const x of b[k]??[])check(x,b.id);for(const a of b.action_refs)if(!actionIds.has(a))errors.push("unknown action "+a);for(const r of b.route.split(" "))if(r!=="internal"&&!routes.has(r))errors.push("unknown route "+r);for(const j of b.compose_with)if(!ids.has(j))errors.push("unknown composition "+j);if((b.tx==="read"||b.tx==="no durable write"||b.held)&&(b.writes.length||b.conditional_writes.length||b.command_kinds.length))errors.push("read/hold mutation "+b.id);}
 for(const x of common.command.read)check(x,"command.read");for(const s of common.command.stages)for(const x of s.writes)check(x,"command."+s.id);for(const x of common.history.insert_fields)check(x,"history.insert");
 const mapped=new Set(rows.flatMap(x=>x.route.split(" ")).filter(x=>routes.has(x)));for(const r of routes)if(!mapped.has(r))errors.push("uncovered route "+r);
 const kinds=new Set(rows.flatMap(x=>x.command_kinds));for(const m of d.contract.command_receipt_integration.mapping)if(!kinds.has(m.kind))errors.push("uncovered kind "+m.kind);for(const k of kinds)if(!d.contract.command_receipt_integration.mapping.some(x=>x.kind===k))errors.push("invalid kind "+k);
 if(rows.length!==ids.size)errors.push("duplicate branch");
 const use=[...fields].map(f=>({field:f,active:rows.filter(x=>[...x.reads,...x.writes,...x.conditional_reads,...x.conditional_writes,...x.insert_defaults].some(v=>v.split("/")[0]===f)).map(x=>x.id),common:common.command.read.some(x=>x.split("/")[0]===f)||common.command.stages.some(s=>s.writes.some(x=>x.split("/")[0]===f))||common.history.insert_fields.includes(f),held:rows.filter(x=>x.held&&x.future_fields?.includes(f)).map(x=>x.id)}));
 return {errors,path_checks:paths.length,unique_paths:new Set(paths.map(x=>x.path)).size,covered_routes:mapped.size,command_kinds:kinds.size,transactions:d.contract.transactions.filter(t=>rows.some(x=>x.tx.split("/").includes(t.id))).length,fields:use,unmapped:use.filter(x=>!x.active.length&&!x.common&&!x.held.length).map(x=>x.field),explicit_action_refs:new Set(rows.flatMap(x=>x.action_refs)).size};
}
function testDelta(rows){
 const cp=x=>JSON.parse(JSON.stringify(x)),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),diff=(a,b,path="")=>{if(same(a,b))return[];if(a!==undefined&&b!==undefined&&a&&b&&typeof a==="object"&&typeof b==="object"&&!Array.isArray(a)&&!Array.isArray(b))return [...new Set([...Object.keys(a),...Object.keys(b)])].flatMap(k=>diff(a[k],b[k],path?path+"/"+k:k));return [path];};
 // Flat row-column snapshots with nested JSON. No row-level locking, actual authorization, full schema or proof tested.
 function allowed(id,pre,post,selectors={},conditional=[],composed=[]){
  const row=rows.find(x=>x.id===id);if(!row||composed.some(x=>!row.compose_with.includes(x)))return false;
  if(conditional.some(x=>!row.conditional_writes.includes(x)))return false;
  let ps=[...row.writes,...row.insert_defaults,...conditional,...composed.flatMap(x=>rows.find(b=>b.id===x).writes)];
  ps=ps.map(x=>x.replace(/\{([a-z]+)\}/g,(_,k)=>selectors[k]??"{UNRESOLVED}")).filter(x=>!x.includes("{UNRESOLVED}"));
  return diff(pre,post).every(x=>ps.some(y=>x===y||x.startsWith(y+"/")));
 }
 const pre={"lessons.copies":{DRAFT:{edit_id:"edit1",content:{price:20},base_latest_change_no:1,saved_at:"t0"},LATEST:{content:{price:20},confirmed_at:"t0"},APPLIED:{targets:{a:{facts:{price:{verdict:"PRESENT",anchor_ref:"e1"},title:{verdict:"PRESENT",anchor_ref:"e2"}}},b:{facts:{price:{verdict:"PRESENT",anchor_ref:"e3"}}}}}},"lessons.draft_generation":1,"lessons.last_save_token":"k1","lessons.latest_change_no":1,"lessons.lifecycle":"ACTIVE","lessons.updated_at":"t0","lessons.shared_target_links":{a:{binding_token:"old"}},"external_targets.lesson_id":"lesson1","external_targets.binding_token":"old","works.accepted_inputs":{g:{rule_ref:"rule",effect_plan:{e:{required:true}}}},"works.selection":{g:{disposition:"ACCEPTED"},h:{disposition:"SELECTED",preaccept_phase:"PREPARING"}},"works.preparation":{h:{ready:true}},"works.current_state":{g:{phase:"EXECUTING",result:"UNDETERMINED",effects:{e:{verdict:"UNDETERMINED",attempt_verdict:"NOT_ATTEMPTED",claim_state:"RESERVED"},f:{verdict:"UNKNOWN",claim_state:"UNRESOLVED"}},dispatches:{d:{state:"RESERVED",execution_guard:{consumed:false}}}}},"works.updated_at":"t0","works.accepted_at":"t0","works.selection_change_no":1,"external_accounts.link_state":"LINKED","external_accounts.updated_at":"t0","access_contexts.scope":{auth_phase:"HUMAN"},"access_contexts.session_usage":"USABLE","access_contexts.blocked_at":null,"access_contexts.cleanup_state":null,"access_contexts.cleanup_evidence_id":null,"materials.media_meta":{rights_state:"NEEDS_CONFIRMATION",width:100},"materials.digest":"old","command_records.receipt":{verdict:"committed"},"history.facts":{a:1}};
 const out=[];
 function t(name,branch,expected,change,selectors={},conditional=[],composed=[],base=pre){const p=cp(base),q=cp(base);change(q);let actual=allowed(branch,p,q,selectors,conditional,composed);out.push({name,branch,expected,actual,pass:actual===expected});}
 const draft=q=>{q["lessons.copies"].DRAFT.content.price=22;q["lessons.draft_generation"]++;q["lessons.last_save_token"]="k2";};
 t("DRAFT exact scoped edit","01B-DRAFT-CHANGE",true,draft);
 t("DRAFT cannot change LATEST","01B-DRAFT-CHANGE",false,q=>{draft(q);q["lessons.copies"].LATEST.content.price=22;});
 t("DRAFT cannot overwrite APPLIED","01B-DRAFT-CHANGE",false,q=>{draft(q);q["lessons.copies"].APPLIED.targets.a.facts.price.anchor_ref="e9";});
 t("DRAFT nochange no mutation","01B-DRAFT-NOCHANGE",true,()=>{});
 t("DRAFT nochange token rotation","01B-DRAFT-NOCHANGE",false,q=>q["lessons.last_save_token"]="k2");
 t("legacy token only with same body","01B-DRAFT-LEGACY",true,q=>{q["lessons.last_save_token"]="real";q["lessons.draft_generation"]++});
 t("legacy normalization content rewrite","01B-DRAFT-LEGACY",false,q=>q["lessons.copies"].DRAFT.content.price=30);
 t("LATEST only","01B-LATEST-DRAFT",true,q=>{q["lessons.copies"].LATEST.content.price=22;q["lessons.latest_change_no"]++});
 t("LATEST cannot discard draft","01B-LATEST-DRAFT",false,q=>delete q["lessons.copies"].DRAFT);
 t("discard exact DRAFT","01B-DISCARD",true,q=>{delete q["lessons.copies"].DRAFT;q["lessons.last_save_token"]=null;q["lessons.draft_generation"]++});
 t("discard cannot purge material","01B-DISCARD",false,q=>delete q["materials.digest"]);
 t("rights only","01B-MATERIAL-RIGHTS",true,q=>q["materials.media_meta"].rights_state="CONFIRMED");
 t("rights cannot rewrite bytes","01B-MATERIAL-RIGHTS",false,q=>q["materials.digest"]="new");
 t("rights cannot change width","01B-MATERIAL-RIGHTS",false,q=>q["materials.media_meta"].width=200);
 t("prep exact selected goal","02A-EDIT",true,q=>{q["works.preparation"].h.ready=false},{goal:"h"});
 t("prep cannot rebase frozen input","02A-EDIT",false,q=>q["works.accepted_inputs"].g.rule_ref="new",{goal:"h"});
 t("prep cannot edit other goal","02A-EDIT",false,q=>q["works.selection"].g.disposition="EXCLUDED",{goal:"h"});
 t("zero acceptance preserves state","02B-ZERO",true,()=>{});
 t("zero acceptance cannot set accepted_at","02B-ZERO",false,q=>q["works.accepted_at"]="t2");
 t("status read no mutation","03-STATUS",true,()=>{});
 t("status cannot extend access","03-STATUS",false,q=>q["access_contexts.expires_at"]="future");
 t("refresh no persistent grant or extension","03-REFRESH",false,q=>q["access_contexts.expires_at"]="future");
 t("exclusive link exact token","03-TARGET-EXCLUSIVE",true,q=>q["external_targets.binding_token"]="new");
 t("exclusive link cannot write shared map","03-TARGET-EXCLUSIVE",false,q=>q["lessons.shared_target_links"].a.binding_token="new",{target:"a"});
 t("shared link exact selected target","03-TARGET-SHARED",true,q=>q["lessons.shared_target_links"].a.binding_token="new",{target:"a"});
 t("shared link cannot write exclusive","03-TARGET-SHARED",false,q=>q["external_targets.lesson_id"]="lesson2",{target:"a"});
 t("discovery cannot auto-link","04-DISCOVER-RESULT",false,q=>q["external_targets.lesson_id"]="lesson2");
 t("consume exact effect and dispatch","03-CONSUME-WRITE",true,q=>{const g=q["works.current_state"].g;g.dispatches.d.state="STARTED";g.dispatches.d.execution_guard.consumed=true;g.effects.e.attempt_verdict="UNKNOWN";g.effects.e.claim_state="UNRESOLVED"},{goal:"g",effect:"e",dispatch:"d"});
 t("consume cannot release another claim","03-CONSUME-WRITE",false,q=>q["works.current_state"].g.effects.f.claim_state="RELEASED",{goal:"g",effect:"e",dispatch:"d"});
 t("consume cannot rewrite frozen","03-CONSUME-WRITE",false,q=>q["works.accepted_inputs"].g.rule_ref="new",{goal:"g",effect:"e",dispatch:"d"});
 t("late result cannot rewrite ended_at","04-REJUDGE",false,q=>q["works.current_state"].g.ended_at="t2",{goal:"g"});
 t("APPLIED exact fact","04-APPLIED",true,q=>q["lessons.copies"].APPLIED.targets.a.facts.price.anchor_ref="e9",{target:"a",fact:"price"});
 t("APPLIED different fact rejected","04-APPLIED",false,q=>q["lessons.copies"].APPLIED.targets.a.facts.title.anchor_ref="e9",{target:"a",fact:"price"});
 t("APPLIED different target rejected","04-APPLIED",false,q=>q["lessons.copies"].APPLIED.targets.b.facts.price.anchor_ref="e9",{target:"a",fact:"price"});
 t("APPLIED unresolved selector rejected","04-APPLIED",false,q=>q["lessons.copies"].APPLIED.targets.a.facts.price.anchor_ref="e9",{target:"a"});
 t("lesson retirement root only","05-LESSON-RETIRE",true,q=>q["lessons.lifecycle"]="DELETED");
 t("retirement cannot erase copies","05-LESSON-RETIRE",false,q=>{q["lessons.lifecycle"]="DELETED";delete q["lessons.copies"].DRAFT});
 t("retirement cannot erase accepted input","05-LESSON-RETIRE",false,q=>delete q["works.accepted_inputs"].g);
 t("account unlink cannot erase APPLIED","05-ACCOUNT-UNLINK",false,q=>delete q["lessons.copies"].APPLIED);
 t("target unlink exact old APPLIED composition","05-TARGET-EXCLUSIVE",true,q=>{q["external_targets.lesson_id"]=null;delete q["lessons.copies"].APPLIED.targets.a},{target:"a"},[],["04-APPLIED-RETIRE"]);
 t("target unlink cannot erase other target","05-TARGET-EXCLUSIVE",false,q=>{q["external_targets.lesson_id"]=null;delete q["lessons.copies"].APPLIED.targets.b},{target:"a"},[],["04-APPLIED-RETIRE"]);
 t("safety fence with pending conditional","03-SAFETY-FENCE",true,q=>{q["access_contexts.scope"].auth_phase="BLOCKED";q["access_contexts.session_usage"]="UNUSABLE";q["access_contexts.blocked_at"]="t1";q["access_contexts.cleanup_state"]="PENDING"}, {},["access_contexts.cleanup_state"]);
 t("safety fence cannot invent disposal proof","03-SAFETY-FENCE",false,q=>q["access_contexts.cleanup_evidence_id"]="fake",{},["access_contexts.cleanup_state"]);
 t("cleanup cannot re-enable session","03-CLEANUP",false,q=>q["access_contexts.session_usage"]="USABLE",{},[],[],{...pre,"access_contexts.session_usage":"UNUSABLE"});
 t("held material purge cannot mutate","05-MATERIAL-CLEANUP",false,q=>q["materials.cleanup"]={reservation_id:"fake"});
 t("stored W06 read cannot alter work","R-W06",false,q=>q["works.updated_at"]="new");
 t("A15 cannot overwrite receipt","R-A15",false,q=>q["command_records.receipt"].verdict="rejected");
 t("observation append cannot overwrite old proof","04-OBSERVE",false,q=>q["history.facts"].a=2);
 return out;
}
const b=read("physical-branch-access-v02.json");const d={dictionary:read("../team-integrated-detail-design/dictionary-v03.json"),contract:read("../team-integrated-detail-design/contract-v03.json"),exchange:read("../team-integrated-detail-design/exchange-v03.json"),lineage:read("data-lineage-v01.json"),actions:read("action-io-trace-v01.json")};const v=verify(b.branches,b.common,d),t=testDelta(b.branches);console.log(JSON.stringify({validation:v,delta:t},null,2));process.exitCode=v.errors.length||t.some(x=>!x.pass)?1:0;
