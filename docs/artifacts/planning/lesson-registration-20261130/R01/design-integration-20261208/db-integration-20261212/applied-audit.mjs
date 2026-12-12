// Synthetic design audit; no product writer, DB or external effects.
import fs from 'node:fs';
const read=p=>JSON.parse(fs.readFileSync(new URL(p,import.meta.url),'utf8'));
function audit(schema,v09,v16,v05,refs){
 const cases=[];
 const canonical=x=>Array.isArray(x)?x.map(canonical):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])):x;
 const eq=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
 const test=(id,actual,expected,kind="SYNTHETIC")=>cases.push({id,kind,actual,expected,pass:eq(actual,expected)});
 const props=schema.$defs.Applied.properties,ref=props.applied_refs.items;
 test("shared content uses existing Content",props.content.$ref,"#/$defs/Content","SOURCE");
 test("applied ref fields remain minimal",Object.keys(ref.properties).sort(),["platform_id","record_id","url"],"SOURCE");
 test("both content/ref required",schema.$defs.Applied.required.slice().sort(),["applied_refs","content"],"SOURCE");
 test("nonempty ref list required",props.applied_refs.minItems,1,"SOURCE");
 test("existing external record supports URL and optional external identity",Object.keys(v09.schema_registry.$defs.ExternalTarget.properties).sort(),["external_id","object_kind","platform_id","url"],"SOURCE");
 test("Fact includes value/time/observation, not absence marker",Object.keys(v09.schema_registry.$defs.Fact.properties).sort(),["field","observation_ref","observed_at","value"],"SOURCE");
 test("previous projection guard exists",v05.semantic_guards.some(g=>g.id==="G22"&&g.predicate==="current_projection"),true,"SOURCE");
 test("current contract pins earlier projection head for sync",v16.binding.service_inventory.rows.some(r=>r.type==="TASK"&&r.action==="SYNC_APPLIED_LESSON"&&r.record_refs.roles.some(x=>x.role==="prior_projection_ref_index")),true,"SOURCE");
 test("Prompie registration scope open",refs.prompie.results.register.outcomes.length,0,"SOURCE");
 test("Soomgo service registration outcome open",refs.soomgo.results.register.outcomes.length,0,"SOURCE");
 test("Taling observed draft not public",refs.taling.results.register.outcomes.map(o=>o.result),["draft_saved"],"SOURCE");
 test("board observed publish separate from draft",["mule","hiphopplaya","hiphople"].map(x=>refs[x].results.register.outcomes[0].result),["published","published","published"],"SOURCE");
 // In-memory resolution view ONLY: fields below are not a proposed persisted record schema.
 // A real resolver must establish identity, lineage, actual scope/effect and fact coverage from V16 records.
 const owner=101,lesson="lesson-1",U="https://example.invalid/shared";
 const target=(id,platform=1,account="external-a",kind="post",environment="live")=>({platform,account,kind,id,environment});
 const key=t=>JSON.stringify([t.platform,t.environment,t.account,t.kind,t.id]);
 const end=(id,opts={})=>({id,owner,lesson,type:"END",action:"CREATE_EXTERNAL",target:target("post-1"),url:U,anchor:id,prior:null,outcome:"SUCCESS",effect:"CONFIRMED",local:"APPLIED",qualified:true,sourceExact:true,uniqueTarget:true,active:true,...opts});
 const R=h=>({platform_id:h.target.platform,url:h.url,record_id:h.id});
 const clone=x=>JSON.parse(JSON.stringify(x));
 function validHead(h,r){return !!h&&h.type==="END"&&["CREATE_EXTERNAL","UPDATE_EXTERNAL","SYNC_APPLIED_LESSON"].includes(h.action)&&h.owner===owner&&h.lesson===lesson&&h.target&&h.target.platform===r.platform_id&&h.url===r.url&&/^https?:\/\/[^\s#]+$/.test(h.url)&&h.qualified===true&&h.sourceExact===true&&h.uniqueTarget===true&&h.active===true&&h.local==="APPLIED"&&((h.action==="SYNC_APPLIED_LESSON"&&h.outcome==="SUCCESS")||(["CONFIRMED","PARTIAL"].includes(h.effect)&&["SUCCESS","FAILED","UNKNOWN"].includes(h.outcome)))&&Number.isSafeInteger(h.anchor)&&h.anchor>0;}
 function validate(rows,heads){if(rows.length===0)return "EMPTY_REQUIRES_NULL";const keys=new Set(),ids=new Set();for(const r of rows){const h=heads[r.record_id];if(!validHead(h,r))return "HEAD_NOT_QUALIFIED";const k=key(h.target);if(keys.has(k)||ids.has(r.record_id))return "DUPLICATE_RELATION";keys.add(k);ids.add(r.record_id);}return "VALID";}
 function advance(old,next){if(!next||next.prior!==old?.id||next.anchor!==old.anchor||key(next.target)!==key(old.target)||next.owner!==old.owner||next.lesson!==old.lesson||!validHead(next,R(next)))return "REJECT";return "ACCEPT";}
 const a=end(10),a2=end(11,{prior:10,anchor:10,action:"UPDATE_EXTERNAL"}),b=end(12,{target:target("post-2"),anchor:12}),differentExternal=end(13,{target:target("post-1",1,"external-b")}),wrongOwner=end(14,{owner:102}),wrongLesson=end(15,{lesson:"lesson-2"}),noScope=end(16,{sourceExact:false}),oldRelation=end(17,{prior:10,anchor:10,action:"UPDATE_EXTERNAL"}),relinked=end(18,{anchor:18}),multi=end(19,{uniqueTarget:false}),read=end(20,{action:"READ_EXTERNAL"}),deleteEnd=end(21,{action:"DELETE_EXTERNAL",active:false}),partial=end(22,{action:"UPDATE_EXTERNAL",prior:10,anchor:10,outcome:"FAILED",effect:"PARTIAL",local:"APPLIED"}),dbFailure=end(23,{action:"UPDATE_EXTERNAL",prior:10,anchor:10,outcome:"FAILED",local:"FAILED"}),possible=end(24,{effect:"POSSIBLE",outcome:"UNKNOWN",local:"UNKNOWN"}),sync=end(25,{action:"SYNC_APPLIED_LESSON",prior:11,anchor:10}),unknownScope=end(26,{qualified:false}),wrongUrl=end(27,{url:"https://example.invalid/other"});
 const heads=Object.fromEntries([a,a2,b,differentExternal,wrongOwner,wrongLesson,noScope,oldRelation,relinked,multi,read,deleteEnd,partial,dbFailure,possible,sync,unknownScope,wrongUrl].map(x=>[x.id,x]));
 test("one verified current ref",validate([R(a)],heads),"VALID");
 test("same canonical target with different record IDs rejected",validate([R(a),R(a2)],heads),"DUPLICATE_RELATION");
 test("same URL distinct proved external targets allowed",validate([R(a),R(b)],heads),"VALID");
 test("same platform/id/URL different verified external accounts distinguishable",validate([R(a),R(differentExternal)],heads),"VALID");
 test("wrong account rejected",validate([R(wrongOwner)],heads),"HEAD_NOT_QUALIFIED");
 test("wrong lesson rejected",validate([R(wrongLesson)],heads),"HEAD_NOT_QUALIFIED");
 test("missing exact source rejected",validate([R(noScope)],heads),"HEAD_NOT_QUALIFIED");
 test("multiple targets not recoverable from one record ref rejected",validate([R(multi)],heads),"HEAD_NOT_QUALIFIED");
 test("read END evidence is not projection head",validate([R(read)],heads),"HEAD_NOT_QUALIFIED");
 test("deleted target not a current head",validate([R(deleteEnd)],heads),"HEAD_NOT_QUALIFIED");
 test("confirmed partial effect with committed projection allowed",validate([R(partial)],heads),"VALID");
 test("confirmed effect but local apply failed not current head",validate([R(dbFailure)],heads),"HEAD_NOT_QUALIFIED");
 test("possible effect without local apply not current head",validate([R(possible)],heads),"HEAD_NOT_QUALIFIED");
 test("qualified internal sync END may be head",validate([R(sync)],heads),"VALID");
 test("shared profile scope not proven",validate([R(unknownScope)],heads),"HEAD_NOT_QUALIFIED");
 test("stored URL mismatch",validate([{...R(wrongUrl),url:U}],heads),"HEAD_NOT_QUALIFIED");
 test("platform ID mismatch",validate([{...R(a),platform_id:2}],heads),"HEAD_NOT_QUALIFIED");
 test("missing record",validate([{...R(a),record_id:999}],heads),"HEAD_NOT_QUALIFIED");
 test("advance exact head",advance(a,a2),"ACCEPT");
 test("stale concurrent fork",advance(a2,oldRelation),"REJECT");
 test("late observation across reincarnation",advance(relinked,oldRelation),"REJECT");
 test("different target cannot advance prior",advance(a,end(30,{target:b.target,prior:10,anchor:10,action:"UPDATE_EXTERNAL"})),"REJECT");
 test("last external ref removed represented null",validate([],heads),"EMPTY_REQUIRES_NULL");
 // Conservative intersection of already-qualified, normalized current values.
 // Missing means not known, null means actual schema-permitted null; arrays atomic, never zip indices.
 const isObj=v=>v!==null&&typeof v==="object"&&!Array.isArray(v),MISSING=Symbol("missing");
 function meet(values,path=""){if(values.some(v=>v===MISSING))return MISSING;if(values.every(isObj)){const out={};const group=["/lesson"].includes(path);
 for(const k of Object.keys(values[0])){if(group&&["session_count","count_basis"].includes(k))continue;const x=meet(values.map(v=>Object.hasOwn(v,k)?v[k]:MISSING),path+"/"+k);if(x!==MISSING)out[k]=x;}
 if(group&&values.every(v=>Object.hasOwn(v,"session_count")&&Object.hasOwn(v,"count_basis"))&&values.every(v=>v.session_count===values[0].session_count&&v.count_basis===values[0].count_basis)){out.session_count=values[0].session_count;out.count_basis=values[0].count_basis;}
 return Object.keys(out).length?out:MISSING;}
 return values.every(v=>eq(v,values[0]))?clone(values[0]):MISSING;}
 const projection=xs=>{if(!xs.length)return null;const x=meet(xs);return x===MISSING?{}:x;};
 const c1={lesson:{title:"보컬",description:"A",participants:{min:5,max:null},session_count:4,count_basis:"TOTAL",options:[{name:"A",price:{amount:50000,basis:"SESSION",currency:"KRW"}},{name:"B",price:{amount:70000,basis:"SESSION",currency:"KRW"}}]}};
 const c2=clone(c1);c2.lesson.description="B";delete c2.lesson.participants.max;c2.lesson.count_basis="MONTH";c2.lesson.options.reverse();
 test("single target preserves verified content",projection([c1]),c1);
 test("conflicting text, unknown max, count basis mismatch, reordered options omitted",projection([c1,c2]),{lesson:{title:"보컬",participants:{min:5}}});
 test("explicit null max confirmed by all preserved",projection([{lesson:{participants:{max:null}}},{lesson:{participants:{max:null}}}]),{lesson:{participants:{max:null}}});
 test("missing value not explicit null",projection([{lesson:{participants:{max:null}}},{}]),{});
 test("confirmed empty array distinct from missing",projection([{lesson:{tags:[]}},{lesson:{tags:[]}}]),{lesson:{tags:[]}});
 test("unknown array not empty",projection([{lesson:{tags:[]}},{}]),{});
 test("common options exactly equal",projection([c1,clone(c1)]),c1);
 test("count and basis not split into misleading fact",projection([{lesson:{session_count:4,count_basis:"TOTAL"}},{lesson:{session_count:4,count_basis:"PACKAGE"}}]),{});
 test("no common facts but existing target",projection([{},c1]),{});
 test("no refs",projection([]),null);
 // Affected/unknown fields are not copied forward as known; verified unaffected values may carry.
 function effective(previous,observation){const x={...previous};for(const field of observation.affected??[]){if(!Object.hasOwn(observation.confirmed??{},field))delete x[field];}for(const field of observation.absent??[])delete x[field];return {...x,...observation.confirmed};}
 test("partial changed scope invalidates unknown changed value",effective({title:"A",description:"B"},{affected:["description"],confirmed:{title:"A"}}),{title:"A"});
 test("explicit absence removes prior fact",effective({title:"A",description:"B"},{absent:["description"]}),{title:"A"});
 test("proved unaffected fact carried",effective({title:"A",description:"B"},{affected:["title"],confirmed:{title:"C"}}),{title:"C",description:"B"});
 return {counts:{total:cases.length,passed:cases.filter(c=>c.pass).length,failed:cases.filter(c=>!c.pass).length,source:cases.filter(c=>c.kind==="SOURCE").length,synthetic:cases.filter(c=>c.kind==="SYNTHETIC").length},cases};
}
const ids=["kmong","taling","soomgo","prompie","mule","hiphopplaya","hiphople"];
const r=audit(read('./lesson-content-v02/json-values.schema.json'),read('../operations-review-v09.json'),read('../operations-recording-contract-v16.json'),read('../db-operations-review-v05.json'),Object.fromEntries(ids.map(id=>[id,read('./reference-data/'+id+'.json')])));
console.log(JSON.stringify(r,null,2));
if(r.counts.failed)process.exitCode=1;
