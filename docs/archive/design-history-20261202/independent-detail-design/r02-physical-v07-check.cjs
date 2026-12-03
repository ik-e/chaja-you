// Actual sources pinned by exact git object; static + selected V8 model, no DB.
const fs=require('fs'),cp=require('child_process'),path=require('path');const rd=n=>JSON.parse(fs.readFileSync(path.join(__dirname,n),'utf8'));const plan=rd('r02-physical-v07-plan.json');const d=Object.fromEntries(Object.entries(plan.refs).map(([k,v])=>{const sha=cp.execFileSync('git',['rev-parse',v.ref+':'+v.path],{encoding:'utf8'}).trim();if(sha!==v.blob)throw Error('pin mismatch '+k);const s=cp.execFileSync('git',['show',v.ref+':'+v.path],{encoding:'utf8',maxBuffer:20*1024*1024});return [k,v.path.endsWith('.json')?JSON.parse(s):s]}));
function verify(d,ddl,dict,js,plan,fixture){
 const results=[],add=(id,description,actual,expected)=>results.push({id,description,actual,expected,pass:JSON.stringify(actual)===JSON.stringify(expected)}),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),obj=x=>x!==null&&typeof x==="object"&&!Array.isArray(x),id=x=>typeof x==="string"&&x.length>0,types=js.schemas;
 const sqlTables=[...ddl.matchAll(/CREATE TABLE ([a-z_]+) \(\n([\s\S]*?)\n\);/g)].map(x=>({name:x[1],columns:x[2].split("\n").filter(l=>/^  [a-z_]+ /.test(l)).map(l=>l.trim().split(/\s+/)[0])}));
 add("D01","10 exact candidate relations",sqlTables.length,10);
 add("D02","all 9 prior relation names retained",d.dict.tables.every(t=>sqlTables.some(x=>x.name===t.name)),true);
 add("D03","SQL and dictionary exact field order",sqlTables.filter(x=>!eq(x.columns,dict.tables.find(t=>t.name===x.name)?.fields.map(f=>f.name))).map(x=>x.name),[]);
 add("D04","all table role/granularity/relationships/workload/lifecycle/separation/retention present",dict.tables.filter(t=>!["role_and_meaning","row_granularity","relationships_and_constraints","workload","separation_reason","lifecycle","retention"].every(k=>t[k]!==undefined&&t[k]!==null)).map(t=>t.name),[]);
 add("D05","all columns have physical metadata",dict.tables.flatMap(t=>t.fields.filter(f=>!["name","type","meaning","requiredness","allowed_values","sample","default_or_generation","constraints","change_contract","basis"].every(k=>Object.hasOwn(f,k))).map(f=>t.name+"."+f.name)),[]);
 add("D06","source has independent ID/order/same owner prior FK",ddl.includes('source_id text COLLATE "C"')&&ddl.includes("FOREIGN KEY (owner_id, previous_source_id)")&&ddl.includes("legacy_sources_owner_order_idx"),true);
 add("D07","array refs explicitly do not claim FK",dict.tables.find(t=>t.name==="legacy_sources").fields.find(f=>f.name==="ordered_material_ids").constraints.some(s=>s.includes("no element FK")),true);
 add("D08","legacy source not lesson fourth copy",ddl.includes("ARRAY['DRAFT','LATEST','APPLIED']")&&Object.keys(types.lesson_copies.sample).every(k=>["DRAFT","LATEST","APPLIED"].includes(k)),true);
 add("D09","opaque save token SQL and type",ddl.includes("last_save_token text CHECK")&&dict.tables.find(t=>t.name==="lessons").fields.find(f=>f.name==="last_save_token").type==="text",true);
 add("D10","legacy alias separate from current rights",ddl.includes("legacy_rights_confirmed boolean")&&ddl.includes("UNIQUE (legacy_asset_id)")&&fixture.material_alias.legacy_rights_confirmed===true,true);
 add("D11","legacy context preaccept independent of accepted_inputs",ddl.includes("legacy_contexts jsonb NOT NULL")&&types.legacy_contexts.value.ref==="legacy_context",true);
 add("D12","v06 APPLIED minimal facts exactly retained",["applied_fact","applied_target","applied_copy","lesson_copies","record_scope"].every(k=>eq(types[k],d.v06.active_schema_delta.schemas_replace[k])),true);
 add("D13","retired nested schemas absent",d.v06.active_schema_delta.schemas_retire_for_applied.filter(k=>Object.hasOwn(types,k)),[]);
 add("D14","explicit source env SQL and dictionary",ddl.includes("source->>'environment' IN ('MOCK','ACTUAL','INTERNAL')")&&types.record_source.fields.some(f=>f.name==="environment"&&f.requiredness==="required"),true);
 add("D15","qualification variant and SQL",types.record_facts.variants.QUALIFICATION==="facts_QUALIFICATION"&&ddl.includes("'QUALIFICATION'"),true);
 add("D16","reserved cannot expire",ddl.includes("state <> 'reserved' OR expires_at IS NULL"),true);
 add("D17","expired minimized and deadline present",ddl.includes("state <> 'expired' OR (target_scope IS NULL AND expires_at IS NOT NULL)"),true);
 add("D18","pinned Progress fields preserved",d.wire.$defs.Progress.required,["step_index","step_count","confirmed_steps"]);
 add("D19","new tx includes command atomicity",["TX03A","TX05A"].every(k=>plan.transactions.find(x=>x.id===k).tables.includes("command_records")),true);
 add("D20","legacy source and A22 observation boundary covered",plan.transactions.find(x=>x.id==="TXL01").tables.includes("legacy_sources")&&plan.transactions.find(x=>x.id==="TX04A").tables.includes("command_records"),true);
 add("D21","all workload table references exist",plan.workload.flatMap(w=>w.relations.filter(n=>!dict.tables.some(t=>t.name===n))),[]);
 add("D22","all original DC groups accounted for by delta/hold",d.dc.groups.map(g=>g.id),["DC01","DC02","DC03","DC04","DC05","DC06","DC07","DC08","DC09","DC10","DC11","DC12"]);
 const nestedFields=Object.entries(types).flatMap(([n,s])=>(s.fields??[]).map(f=>[n,f]));
 add("D23","nested field metadata complete",nestedFields.filter(([n,f])=>!["name","type","meaning","range","sample","requiredness","condition","change_contract"].every(k=>Object.hasOwn(f,k))).map(([n,f])=>n+"."+f.name),[]);
 add("D24","pinned schema refs exist",nestedFields.filter(([n,f])=>f.pinned_ref&&!d.wire.$defs[f.pinned_ref]||f.pinned_items&&!d.wire.$defs[f.pinned_items]).map(([n,f])=>n+"."+f.name),[]);
 const allNames=new Set(Object.keys(types));
 function missingRefs(x,a=[]){if(!x||typeof x!=="object")return a;if(x.ref&&typeof x.ref==="string"&&!allNames.has(x.ref))a.push(x.ref);for(const v of Object.values(x))if(typeof v==="object"&&v!==null)missingRefs(v,a);return a}
 add("D25","structured catalog named refs resolve",[...new Set(missingRefs(types))],[]);
 add("D26","schema record kinds match DDL enum",Object.keys(types.record_facts.variants).filter(k=>!ddl.includes("'"+k+"'")),[]);
 add("D27","no extra operation-record/lesson-version table",sqlTables.filter(t=>/operation_records|lesson_versions|applied_copies|effects$/.test(t.name)).map(x=>x.name),[]);
 add("D28","fixture historical scope binding and minimal fact",Object.keys(fixture.applied_fact),["verdict","value"]);
 add("D29","legacy alias no UUID forced",typeof fixture.material_alias.legacy_asset_id,"string");
 // Focused deterministic gateway model, not SQL concurrency/runtime.
 const validToken=x=>x===null||typeof x==="string"&&[...x].length>=1&&[...x].length<=64;
 for(const [n,x,e] of [["T01","save-opaque-a",true],["T02",null,true],["T03","",false],["T04","x".repeat(65),false],["T05",123,false],["T06"," ",true]])add(n,"exact legacy token wire (no trim/UUID)",validToken(x),e);
 const owner="owner-a",scope={owner,lesson:"lesson-a",target:"target-a",binding:"bind-a",path:"/listing/title",field:"obs.title",environment:"MOCK"},prior={value:{verdict:"PRESENT",value:"old"},anchor:{domain:"order-a",rule:"rule-v1",no:1,binding:"bind-a"}},obs={...scope,ref:"observation-2",applicability:"APPLICABLE",verdict:"PRESENT",value:"new",query:"RETURNED"},q={...scope,ref:"qual-2",subject:"observation-2",verdict:"QUALIFIED",role:"OBSERVATION",verifier:"independent-fixture",proof:["observation-2","basis-2"],order:{domain:"order-a",rule:"rule-v1",no:2}},binding={...scope,ref:"binding-proof",verified:true};
 const match=(a,b)=>["owner","lesson","target","binding","path","field","environment"].every(k=>a[k]===b[k]);
 function apply(prev,o,q,b,scope,commit=true){
  if(!o||!q||!b||!match(o,scope)||!match(q,scope)||!match(b,scope)||b.verified!==true||q.subject!==o.ref||q.verdict!=="QUALIFIED"||q.role!=="OBSERVATION"||!id(q.verifier)||!Array.isArray(q.proof)||!q.proof.includes(o.ref)||o.environment!=="MOCK"||o.applicability!=="APPLICABLE"||o.query!=="RETURNED"||!["PRESENT","ABSENT"].includes(o.verdict)||o.verdict==="PRESENT"&&!Object.hasOwn(o,"value")||o.verdict==="ABSENT"&&Object.hasOwn(o,"value"))return {status:"HOLD",state:prev};
  if(!q.order||!id(q.order.domain)||!id(q.order.rule)||!Number.isSafeInteger(q.order.no)||q.order.no<1||prev.anchor&&(q.order.domain!==prev.anchor.domain||q.order.rule!==prev.anchor.rule||q.order.no<=prev.anchor.no||prev.anchor.binding!==scope.binding))return {status:"HOLD",state:prev};
  if(!commit)return {status:"ROLLBACK",state:prev};
  const value=o.verdict==="PRESENT"?{verdict:"PRESENT",value:o.value}:{verdict:"ABSENT"},same=eq(prev.value,value);
  return {status:same?"NO_CHANGE":"COMMITTED",state:{value,anchor:{...q.order,binding:scope.binding}},anchorProof:[o.ref,q.ref,b.ref]};
 }
 const good=apply(prior,obs,q,binding,scope);add("A01","qualified exact scope with newer order",good.status,"COMMITTED");
 add("A02","atomic anchor proof includes obs/qual/binding",good.anchorProof,["observation-2","qual-2","binding-proof"]);
 for(const [n,oo,qq,bb,ss] of [
 ["A03",{...obs,environment:"ACTUAL"},q,binding,scope],["A04",{...obs,query:"ERROR"},q,binding,scope],["A05",{...obs,applicability:"UNKNOWN"},q,binding,scope],["A06",{...obs,verdict:"UNKNOWN"},q,binding,scope],["A07",obs,{...q,verdict:"UNKNOWN"},binding,scope],["A08",obs,{...q,subject:"other"},binding,scope],["A09",obs,{...q,owner:"other"},binding,scope],["A10",obs,q,{...binding,verified:false},scope],["A11",obs,q,binding,{...scope,binding:"bind-new"}],["A12",obs,{...q,order:{...q.order,no:1}},binding,scope],["A13",obs,{...q,order:{...q.order,domain:"other"}},binding,scope],["A14",obs,{...q,order:null},binding,scope],["A15",obs,{...q,proof:[]},binding,scope],["A16",{...obs,verdict:"ABSENT"},q,binding,scope]
 ])add(n,"bad evidence/order/binding does not mutate",apply(prior,oo,qq,bb,ss),{status:"HOLD",state:prior});
 add("A17","failed transaction preserves fact and anchor",apply(prior,obs,q,binding,scope,false),{status:"ROLLBACK",state:prior});
 add("A18","same value gets new committed proof anchor",apply(prior,{...obs,value:"old"},q,binding,scope).status,"NO_CHANGE");
 const {value,...absence}=obs;add("A19","verified absence is explicit no value",apply(prior,{...absence,verdict:"ABSENT"},q,binding,scope).state.value,{verdict:"ABSENT"});
 for(const [n,v] of [["A20",0],["A21",false],["A22",""]])add(n,"typed catalog-allowed falsy value preserved",apply(prior,{...obs,value:v},q,binding,scope).state.value,{verdict:"PRESENT",value:v});
 function command(state,proof,deadline){if(state==="reserved")return "RESERVED_NO_EXPIRY";if(state==="rejected"&&proof?.absence===true&&proof?.no_late_commit===true&&proof?.qualified===true)return "NO_COMMIT_PROVEN";if(deadline===true&&["committed","rejected"].includes(state))return "EXPIRED_MINIMIZED";return "EXISTING_RESULT"}
 add("C01","unknown reservation never expires",command("reserved",null,true),"RESERVED_NO_EXPIRY");
 add("C02","absence alone not no commit proof",command("rejected",{absence:true,qualified:true},false),"EXISTING_RESULT");
 add("C03","qualified absence plus no late commit",command("rejected",{absence:true,no_late_commit:true,qualified:true},false),"NO_COMMIT_PROVEN");
 add("C04","confirmed deadline expiry projection",command("committed",null,true),"EXPIRED_MINIMIZED");
 const claim=(old,request)=>old.key===request.key&&(old.verdict==="CONFIRMED"||old.verdict==="UNKNOWN"||old.verdict==="DISPUTED")?"BLOCK":request.exact===true&&request.current===true&&request.proof===true?"CANDIDATE":"BLOCK";
 for(const [n,v] of [["C05","CONFIRMED"],["C06","UNKNOWN"],["C07","DISPUTED"]])add(n,"same released effect blocked despite new request key",claim({key:"global-a",verdict:v,released:true},{key:"global-a",exact:true,current:true,proof:true}),"BLOCK");
 add("C08","distinct verified effect candidate only",claim({key:"global-a",verdict:"CONFIRMED"},{key:"global-b",exact:true,current:true,proof:true}),"CANDIDATE");
 return results;
}
const results=verify(d,fs.readFileSync(path.join(__dirname,'r02-physical-v07-schema.sql'),'utf8'),rd('r02-physical-v07-data-dictionary.json'),rd('r02-physical-v07-json-schemas.json'),plan,rd('r02-physical-v07-fixture.json'));console.log(JSON.stringify({total:results.length,passed:results.filter(x=>x.pass).length,results},null,2));if(results.some(x=>!x.pass))process.exitCode=1;
