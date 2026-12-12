// Source and synthetic platform reference review. No actual monitoring/activation.
import fs from 'node:fs';
import crypto from 'node:crypto';
const read=p=>JSON.parse(fs.readFileSync(new URL(p,import.meta.url),'utf8'));
function audit(design,schema,v09,v16,stage,refs,blobs){
 const cases=[],canon=x=>Array.isArray(x)?x.map(canon):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canon(x[k])])):x;
 const eq=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
 const test=(id,actual,expected,kind="SYNTHETIC")=>cases.push({id,kind,actual,expected,pass:eq(actual,expected)});
 const src=(id,a,e)=>test(id,a,e,"SOURCE");
 const defs=schema.$defs,op=v09.schema_registry.$defs,rows=v16.binding.service_inventory.rows;
 const row=(action,type)=>rows.find(r=>r.action===action&&r.type===type);
 src("four tables, 33 columns",[design.physical.table_count,design.physical.column_count],[4,33]);
 src("platform fields unchanged",design.physical.tables.platforms.map(x=>x[0]),["id","version","name","is_supported","homepage_url","reference","created_at","updated_at"]);
 src("existing table-wide version policy",design.version_policy.includes("table-wide"),true);
 src("reference root shape",defs.PlatformReference.required.slice().sort(),["results","screens"]);
 src("four business result keys",defs.PlatformReference.properties.results.required.slice().sort(),["delete","query","register","update"]);
 src("required field tri-state shape",defs.Field.properties.required.anyOf.map(x=>x.type).sort(),["boolean","null"]);
 src("unobserved field list nullable",defs.Screen.properties.fields.anyOf.some(x=>x.type==="null"),true);
 src("transition effect write optional",defs.Transition.properties.effect.required,["detail"]);
 src("result empty outcomes allowed",defs.Result.properties.outcomes.minItems??0,0);
 src("rule object does not constrain operators",Object.keys(defs.Rule.properties.when).sort(),["minProperties","type"]);
 src("monitor TASK exact baseline",op.TASK_MONITOR_PLATFORM_REFERENCE.required.slice().sort(),["platform_id","platforms_version"]);
 src("monitor SUCCESS retains comparison evidence",op.END_MONITOR_PLATFORM_REFERENCE.oneOf[0].properties.result.required.slice().sort(),["changed","observation_ref","observed_digest"]);
 src("monitor digest shape",op.END_MONITOR_PLATFORM_REFERENCE.oneOf[0].properties.result.properties.observed_digest.pattern,"^[a-f0-9]{64}$");
 src("update TASK reviewed baseline",op.TASK_UPDATE_PLATFORM_REFERENCE.required.slice().sort(),["platform_id","platforms_version","review_ref"]);
 src("conditional monitor evidence role",row("UPDATE_PLATFORM_REFERENCE","TASK").record_refs.roles.some(x=>x.role==="monitor_evidence"),true);
 src("V16 successful update version only",v16.replace_schema_defs.END_UPDATE_PLATFORM_REFERENCE.oneOf[0].properties.result.required,["platforms_version"]);
 src("V16 non-success retained changed",v16.replace_schema_defs.END_UPDATE_PLATFORM_REFERENCE.oneOf.slice(1).every(x=>Object.hasOwn(x.properties.result.properties,"changed")),true);
 src("historical reader immutable",v16.binding.versioning.includes("immutable"),true);
 src("execution pins version",["CONVERT_PLATFORM_INPUT","CREATE_EXTERNAL","UPDATE_EXTERNAL","DELETE_EXTERNAL","READ_EXTERNAL","VERIFY_EXTERNAL"].every(a=>row(a,"TASK").data_fields.includes("platforms_version")),true);
 src("no invented user cause for monitoring",row("MONITOR_PLATFORM_REFERENCE","TASK").record_refs.causal_requests,[]);
 src("prior stage1 count",stage.counts.fields,175);
 src("seven reference blobs match pinned original",blobs.every(x=>x.actual===x.expected),true);
 const stats={},whenKeys=new Set(),thenKeys=new Set();
 for(const [id,r] of Object.entries(refs)){const s=Object.values(r.screens),fields=s.flatMap(x=>x.fields??[]),rules=s.flatMap(x=>x.rules??[]),tr=s.flatMap(x=>x.transitions??[]);for(const rule of rules){Object.keys(rule.when).forEach(x=>whenKeys.add(x));Object.keys(rule.then).forEach(x=>thenKeys.add(x));}stats[id]={screens:s.length,fields:fields.length,unknown_required:fields.filter(x=>x.required===null).length,unknown_field_lists:s.filter(x=>x.fields===null).length,rules:rules.length,groups:s.flatMap(x=>x.groups??[]).length,transitions:tr.length,unknown_destination:tr.filter(x=>!x.to).length,observed_write:tr.filter(x=>x.effect?.write).length,outcomes:Object.values(r.results).reduce((n,x)=>n+x.outcomes.length,0),unknown_outcomes:Object.entries(r.results).filter(([k,x])=>x.outcomes.length===0).map(([k])=>k)};}
 const totals=Object.fromEntries(["screens","fields","unknown_required","unknown_field_lists","rules","groups","transitions","unknown_destination","observed_write","outcomes"].map(k=>[k,Object.values(stats).reduce((n,s)=>n+s[k],0)]));totals.unknown_outcomes=Object.values(stats).reduce((n,s)=>n+s.unknown_outcomes.length,0);
 src("observed V04 totals",totals,{screens:70,fields:175,unknown_required:89,unknown_field_lists:14,rules:20,groups:10,transitions:80,unknown_destination:3,observed_write:17,outcomes:23,unknown_outcomes:9});
 const whenAllowed=["all","all_active_package_values","always","changed","entry","equals","field","row_exists"],thenAllowed=["calculate","disable_groups","enable_groups","hide","reload_options","repeat","require","require_representative_image","set_initial","show","show_sections"];
 src("all observed top-level when keys reviewed",Array.from(whenKeys).sort(),whenAllowed.slice().sort());
 src("all observed top-level then keys reviewed",Array.from(thenKeys).sort(),thenAllowed.slice().sort());
 const copy=x=>JSON.parse(JSON.stringify(x));const b=refs.kmong;
 const rearranged={results:b.results,screens:b.screens};
 test("JSON object key order not drift",eq(b,rearranged),true);
 const newLimit=copy(b);newLimit.screens.pricing.fields.find(f=>f.name==="금액(VAT 포함)").constraints.min=6000;
 test("numeric constraint change detectable",eq(b,newLimit),false);
 const missing=copy(b);delete missing.screens.pricing.fields.find(f=>f.name==="금액(VAT 포함)").constraints.min;
 test("missing limit not equal to baseline",eq(b,missing),false);
 const known=copy(b);const unknown=known.screens.profile.fields.find(f=>f.required===null);unknown.required=false;
 test("unknown vs optional not equal",eq(b,known),false);
 const reordered=copy(b);reordered.screens.pricing.groups[0].keys.reverse();
 test("arrays not blindly sorted",eq(b,reordered),false);
 const typos={when:{field:"x",equals:true},then:{requrie:["x"]}};
 function knownOperators(r){return Object.keys(r.when??{}).every(k=>whenAllowed.includes(k))&&Object.keys(r.then??{}).every(k=>thenAllowed.includes(k));}
 test("existing operator names recognized for review",Object.values(refs).every(r=>Object.values(r.screens).every(s=>(s.rules??[]).every(knownOperators))),true);
 test("unrecognized rule operator stops",knownOperators(typos),false);
 // Resolved comparison facts are a test view, not proposed stored columns.
 function observe(s){if(s.allowed===false)return {outcome:"FAILED",reason:"EXTERNAL_REJECT"};if(!s.baselineExists)return {outcome:"UNKNOWN",reason:"NO_BASELINE"};if(!s.scopeExact||!s.evidenceDurable||!s.digestValid||!s.normalizerPinned)return {outcome:"UNKNOWN",reason:"UNQUALIFIED"};if(!s.coverageComplete)return {outcome:"UNKNOWN",...(s.provenDiff?{changed:true}:{}),reason:"INCOMPLETE"};if(s.ambiguous||s.baselineUnknownOnly)return {outcome:"UNKNOWN",reason:"UNRESOLVED_COMPARISON"};return {outcome:"SUCCESS",changed:!eq(s.before,s.after)};}
 const obs={allowed:true,baselineExists:true,scopeExact:true,evidenceDurable:true,digestValid:true,normalizerPinned:true,coverageComplete:true,before:{min:5000},after:{min:5000}};
 test("qualified unchanged",observe(obs),{outcome:"SUCCESS",changed:false});
 test("qualified change",observe({...obs,after:{min:6000}}),{outcome:"SUCCESS",changed:true});
 test("unknown scope not no-change",observe({...obs,scopeExact:false}),{outcome:"UNKNOWN",reason:"UNQUALIFIED"});
 test("partial unchanged cannot certify whole requested scope",observe({...obs,coverageComplete:false}),{outcome:"UNKNOWN",reason:"INCOMPLETE"});
 test("known difference retained within incomplete scope",observe({...obs,coverageComplete:false,provenDiff:true,after:{min:6000}}),{outcome:"UNKNOWN",changed:true,reason:"INCOMPLETE"});
 test("observation reference missing",observe({...obs,evidenceDurable:false}),{outcome:"UNKNOWN",reason:"UNQUALIFIED"});
 test("digest mismatch",observe({...obs,digestValid:false}),{outcome:"UNKNOWN",reason:"UNQUALIFIED"});
 test("unpinned normalization",observe({...obs,normalizerPinned:false}),{outcome:"UNKNOWN",reason:"UNQUALIFIED"});
 test("explicit access denial",observe({...obs,allowed:false}),{outcome:"FAILED",reason:"EXTERNAL_REJECT"});
 test("null baseline not fake no-change",observe({...obs,baselineExists:false}),{outcome:"UNKNOWN",reason:"NO_BASELINE"});
 test("baseline unknown newly known is not proved historical change",observe({...obs,baselineUnknownOnly:true,after:{min:6000}}),{outcome:"UNKNOWN",reason:"UNRESOLVED_COMPARISON"});
 test("ambiguous disappearance",observe({...obs,ambiguous:true,after:{}}),{outcome:"UNKNOWN",reason:"UNRESOLVED_COMPARISON"});
 // Shared release allocation; current platform row's pinned version may be older than global latest.
 const max=2147483647;
 function apply(s){if(!s.authorized||!s.reviewExact||!s.candidateVerified||!s.registryReady||!s.pinnedSchema||!s.unaffectedPreserved||!s.gate)return {status:"BLOCKED"};if(s.current!==s.baseline)return {status:"STALE"};if(s.evidencePlatform!==s.platform)return {status:"BLOCKED"};if(s.initial===true&&!s.explicitBootstrap)return {status:"BLOCKED"};if(eq(s.before,s.after))return {status:"NO_CHANGE",version:s.current};if(!Number.isInteger(s.global)||s.global<s.current||s.global>=max)return {status:"BLOCKED"};const next=s.global+1;if(s.commit==="UNKNOWN")return {status:"RECONCILE"};if(s.commit==="FAILED")return {status:"ROLLBACK"};return {status:"APPLIED",version:next};}
 const app={authorized:true,reviewExact:true,candidateVerified:true,registryReady:true,pinnedSchema:true,unaffectedPreserved:true,gate:true,current:4,baseline:4,global:6,platform:2,evidencePlatform:2,before:{min:5000},after:{min:6000},commit:"OK"};
 test("changed platform uses next table-wide release not row+1",apply(app),{status:"APPLIED",version:7});
 test("other platform changed earlier, exact target baseline still valid",apply({...app,global:8}),{status:"APPLIED",version:9});
 test("same platform stale review",apply({...app,current:5}),{status:"STALE"});
 test("no reference change preserves version",apply({...app,after:app.before}),{status:"NO_CHANGE",version:4});
 test("candidate review absent",apply({...app,reviewExact:false}),{status:"BLOCKED"});
 test("candidate invalid",apply({...app,candidateVerified:false}),{status:"BLOCKED"});
 test("candidate old registry unavailable",apply({...app,registryReady:false}),{status:"BLOCKED"});
 test("unaffected known facts erased by partial candidate",apply({...app,unaffectedPreserved:false}),{status:"BLOCKED"});
 test("different platform evidence",apply({...app,evidencePlatform:1}),{status:"BLOCKED"});
 test("unserialized release",apply({...app,gate:false}),{status:"BLOCKED"});
 test("version integer overflow",apply({...app,global:max}),{status:"BLOCKED"});
 test("unknown DB commit reconcile same attempt",apply({...app,commit:"UNKNOWN"}),{status:"RECONCILE"});
 test("known rollback no applied version",apply({...app,commit:"FAILED"}),{status:"ROLLBACK"});
 test("null initial requires explicit review basis",apply({...app,before:null,initial:true,explicitBootstrap:false}),{status:"BLOCKED"});
 test("bootstrap candidate possible under reviewed policy only",apply({...app,before:null,initial:true,explicitBootstrap:true}),{status:"APPLIED",version:7});
 // Synthetic registry keeps exact (platform_id, version) mapping, cannot mutate a registered pair.
 const archive=new Map([["1:4",{ref:"A4",schema:"S1"}],["2:4",{ref:"B4",schema:"S1"}]]);
 function publish(k,value){if(archive.has(k))return eq(archive.get(k),value)?"EXISTS":"CONFLICT";archive.set(k,copy(value));return "PUBLISHED";}
 test("archive new reference",publish("1:5",{ref:"A5",schema:"S1"}),"PUBLISHED");
 test("historic pair immutable",publish("1:4",{ref:"A-mutated",schema:"S1"}),"CONFLICT");
 test("same version same exact artifact",publish("1:4",{ref:"A4",schema:"S1"}),"EXISTS");
 test("unchanged platform remains resolvable",archive.get("2:4"),{ref:"B4",schema:"S1"});
 test("historical pin remains resolvable",archive.get("1:4"),{ref:"A4",schema:"S1"});
 test("missing historical pin cannot use latest",archive.get("1:3")??"MISSING","MISSING");
 // Execution eligibility is a separate current check; old approvals remain historical evidence.
 function execution(s){if(!s.support||!s.reference||!s.permission||!s.goalReady||!s.currentEvidence||!s.policyValid||!s.approvalValid)return "BLOCK";if(s.driftKnown||s.driftUnknownCritical)return "REVIEW";if(s.approvalPlatform!==s.platform)return "BLOCK";if(s.approvedVersion!==s.rowVersion)return "REVALIDATE";return "ELIGIBLE_NOT_EXECUTED";}
 const ready={support:true,reference:true,permission:true,goalReady:true,currentEvidence:true,policyValid:true,approvalValid:true,driftKnown:false,driftUnknownCritical:false,approvalPlatform:2,platform:2,approvedVersion:4,rowVersion:4,global:6};
 test("other platform release does not alone invalidate same pin",execution(ready),"ELIGIBLE_NOT_EXECUTED");
 test("affected platform pin changed",execution({...ready,rowVersion:7}),"REVALIDATE");
 test("known drift even before release",execution({...ready,driftKnown:true}),"REVIEW");
 test("critical comparison unresolved",execution({...ready,driftUnknownCritical:true}),"REVIEW");
 test("support flag false blocks",execution({...ready,support:false}),"BLOCK");
 test("support true with no reference blocks",execution({...ready,reference:false}),"BLOCK");
 test("support true with no actual permission blocks",execution({...ready,permission:false}),"BLOCK");
 test("required goal unknown",execution({...ready,goalReady:false}),"BLOCK");
 test("old approval invalid/consumed",execution({...ready,approvalValid:false}),"BLOCK");
 test("other platform approval invalid",execution({...ready,approvalPlatform:1}),"BLOCK");
 test("current evidence unavailable",execution({...ready,currentEvidence:false}),"BLOCK");
 function successVersion(base,end,actualChanged){if(!Number.isInteger(base)||!Number.isInteger(end)||base<1||end<base)return "INVALID";return (end>base)===actualChanged?"VALID":"INVALID";}
 test("derive success changed with exact baseline",successVersion(4,7,true),"VALID");
 test("derive no change",successVersion(4,4,false),"VALID");
 test("higher version alone not real change",successVersion(4,7,false),"INVALID");
 test("lower version invalid",successVersion(4,3,true),"INVALID");
 return {counts:{total:cases.length,passed:cases.filter(c=>c.pass).length,failed:cases.filter(c=>!c.pass).length,source:cases.filter(c=>c.kind==="SOURCE").length,synthetic:cases.filter(c=>c.kind==="SYNTHETIC").length},stats,totals,cases};
}
const design=read('./design.json');
const ids=["kmong","taling","soomgo","prompie","mule","hiphopplaya","hiphople"];
const blob=p=>{const b=fs.readFileSync(new URL(p,import.meta.url));return crypto.createHash('sha1').update(Buffer.from('blob '+b.length+'\0')).update(b).digest('hex');};
const blobs=ids.map(platform=>({platform,actual:blob('./reference-data/'+platform+'.json'),expected:design.reference_files.find(x=>x.file==='reference-data/'+platform+'.json').blob}));
const r=audit(design,read('./lesson-content-v02/json-values.schema.json'),read('../operations-review-v09.json'),read('../operations-recording-contract-v16.json'),read('./lesson-content-v02/stage1-verification-20261212.json'),Object.fromEntries(ids.map(id=>[id,read('./reference-data/'+id+'.json')])),blobs);
console.log(JSON.stringify(r,null,2));
if(r.counts.failed)process.exitCode=1;
