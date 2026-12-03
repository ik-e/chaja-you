// v0.6 selected logical tests; original historical fixture read-only; no DB, product, or provider calls.
const fs=require('fs'),path=require('path');const rd=n=>fs.readFileSync(path.join(__dirname,n),'utf8');
const guard=rd('r03-independent-fixture-boundary-check.cjs');
const oldGuard=new Function(guard.slice(guard.indexOf('function validateFixture('),guard.indexOf('\nfunction runCases('))+'\nreturn validateFixture;')();
function run(fixture,oldGuard){
 const C=x=>JSON.parse(JSON.stringify(x)),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),U=n=>"00000000-0000-4000-8000-"+String(n).padStart(12,"0"),res=[],add=(id,name,actual,expected)=>res.push({id,name,actual,expected,pass:eq(actual,expected)});
 const l=fixture.rows.lessons[0],t=fixture.rows.external_targets[0],ob=fixture.rows.history.find(h=>h.record_kind==="OBSERVATION");
 const base={owner:l.owner_id,lesson:l.lesson_id,target:t.target_id,token:t.binding_token,environment:"MOCK",account:t.external_account_id};
 // Explicit synthetic evidence. Numeric order is a synthetic source ordering proof, not real platform order or wall clock.
 const link={...base,kind:"BINDING",link:"LINKED",proof_ref:U(801),order:1};
 const o={...base,kind:"OBSERVATION",id:ob.record_id,path:ob.scope.path,field:ob.facts.field_key,verdict:ob.facts.verdict,value:C(ob.facts.value),order:2,qualified:true,applicability:"APPLICABLE",query:"RETURNED",binding_proof:link.proof_ref};
 const empty={lesson:l.lesson_id,owner:l.owner_id,copies:{DRAFT:C(l.copies.DRAFT),LATEST:C(l.copies.LATEST)},links:{[t.target_id]:link},history:[]};
 const exact=(a,b)=>["owner","lesson","target","token","environment","account"].every(k=>a?.[k]===b?.[k]);
 const fact=x=>x.verdict==="ABSENT"?{verdict:"ABSENT"}:{verdict:"PRESENT",value:C(x.value)};
 function validObs(s,x){
  const current=s.links[x.target];return !!current&&current.link==="LINKED"&&exact(x,current)&&x.owner===s.owner&&x.lesson===s.lesson&&x.environment==="MOCK"&&x.qualified===true&&x.applicability==="APPLICABLE"&&x.query==="RETURNED"&&x.binding_proof===current.proof_ref&&Number.isSafeInteger(x.order)&&x.order>current.order&&typeof x.path==="string"&&(x.path===""||x.path.startsWith("/"))&&typeof x.field==="string"&&x.field.length>0&&(["PRESENT","ABSENT"].includes(x.verdict))&&(x.verdict==="PRESENT"?Object.hasOwn(x,"value")&&!([undefined,null].includes(x.value)):!Object.hasOwn(x,"value"))
 }
 function anchors(s,x){return s.history.filter(e=>e.kind==="MUTATION"&&e.action==="APPLY_OBSERVATION"&&e.committed&&exact(e.scope,x)).flatMap(e=>e.observations).filter(y=>y.path===x.path&&y.field===x.field)}
 function priorAnchor(s,x){const a=anchors(s,x);if(!a.length)return null;return a.reduce((p,c)=>p.order>c.order?p:c)}
 function apply(state,x,fail=false){
  const s=C(state);
  if(!validObs(s,x))return {status:"NO_APPLY",state:s};
  const old=priorAnchor(s,x),current=s.copies.APPLIED?.targets?.[x.target]?.facts?.[x.path]?.[x.field];
  if(current&&(!old||!eq(current,fact(old))))return {status:"HOLD_ANCHOR_MISSING_OR_INCONSISTENT",state:s};
  if(!current&&old)return {status:"HOLD_ANCHOR_MISSING_OR_INCONSISTENT",state:s};
  if(old&&x.order<old.order)return {status:"OLDER",state:s};
  if(old&&x.order===old.order){return {status:old.id===x.id&&eq(fact(old),fact(x))?"REPLAY":"HOLD_ORDER_CONFLICT",state:s}}
  if(fail)return {status:"ROLLBACK",state:s};
  s.copies.APPLIED??={targets:{}};const tar=s.copies.APPLIED.targets[x.target]??={facts:{}};tar.facts[x.path]??={};tar.facts[x.path][x.field]=fact(x);
  // The synthetic model embeds normalized proof data to emulate history join; actual design stores proof_ids only, not duplicated values in MUTATION.
  s.history.push({kind:"MUTATION",action:"APPLY_OBSERVATION",committed:true,scope:{owner:x.owner,lesson:x.lesson,target:x.target,token:x.token,environment:x.environment,account:x.account},proof_ids:[x.id,x.binding_proof],observations:[C(x)],changed:!eq(current,fact(x))});
  return {status:current&&eq(current,fact(x))?"NO_CHANGE_ANCHOR_ADVANCED":"APPLIED",state:s}
 }
 function unlink(state,id){const s=C(state),x=s.links[id];if(!x)return s;s.links[id]={...x,link:"UNLINKED",order:5};if(s.copies.APPLIED){delete s.copies.APPLIED.targets[id];if(!Object.keys(s.copies.APPLIED.targets).length)delete s.copies.APPLIED}return s}
 const v=s=>s.copies.APPLIED?.targets?.[base.target]?.facts?.[o.path]?.[o.field];
 const a=apply(empty,o);add("A01","positive current observation",a.status,"APPLIED");add("A02","minimal current fact",v(a.state),{verdict:"PRESENT",value:o.value});
 add("A03","DRAFT/LATEST unaffected",[a.state.copies.DRAFT,a.state.copies.LATEST],[empty.copies.DRAFT,empty.copies.LATEST]);
 const price={...o,id:U(802),path:"/listing/price",field:"obs.price",value:200000,order:3};const b=apply(a.state,price);
 add("A04","partial update keeps other facts",[v(b.state),b.state.copies.APPLIED.targets[base.target].facts[price.path][price.field]],[v(a.state),{verdict:"PRESENT",value:200000}]);
 add("A05","old exact observation cannot overwrite",apply(b.state,{...o,id:U(803),value:"older",order:1}).status,"NO_APPLY");
 const newer=apply(b.state,{...o,id:U(804),value:"새 제목",order:4});
 add("A06","new confirmed exact field updates",v(newer.state),{verdict:"PRESENT",value:"새 제목"});
 add("A07","delayed older qualified evidence rejected",apply(newer.state,{...o,id:U(805),order:3,value:"늦은 결과"}).status,"OLDER");
 add("A08","same order conflicting evidence holds",apply(newer.state,{...o,id:U(806),order:4,value:"충돌"}).status,"HOLD_ORDER_CONFLICT");
 add("A09","exact replay no extra event",apply(a.state,o),{status:"REPLAY",state:a.state});
 const same=apply(a.state,{...o,id:U(807),order:3});add("A10","verified same value advances anchor only",same.status,"NO_CHANGE_ANCHOR_ADVANCED");add("A11","same value fact unchanged",v(same.state),v(a.state));
 for(const [id,mut] of [["A12",{verdict:"UNKNOWN"}],["A13",{query:"ERROR"}],["A14",{applicability:"NOT_APPLICABLE"}],["A15",{qualified:false}],["A16",{environment:"ACTUAL"}],["A17",{lesson:"wrong"}],["A18",{target:"wrong"}],["A19",{account:"wrong"}],["A20",{token:"old"}],["A21",{binding_proof:"wrong"}]])add(id,"unqualified or wrong scope keeps current fact",apply(a.state,{...o,...mut,order:3}),{status:"NO_APPLY",state:a.state});
 const zero=apply(a.state,{...o,id:U(808),order:3,value:0});add("A22","zero preserved",v(zero.state),{verdict:"PRESENT",value:0});
 const fals=apply(a.state,{...o,id:U(809),order:3,value:false});add("A23","false preserved",v(fals.state),{verdict:"PRESENT",value:false});
 const absent={...o,id:U(810),order:3,verdict:"ABSENT"};delete absent.value;const ab=apply(a.state,absent);add("A24","confirmed absence distinct from missing",v(ab.state),{verdict:"ABSENT"});
 add("A25","unknown after confirmed absence preserves",apply(ab.state,{...o,verdict:"UNKNOWN",order:4}).state,ab.state);
 add("A26","absence with value invalid",apply(a.state,{...absent,value:"x"}).status,"NO_APPLY");
 const detached=unlink(newer.state,base.target);add("A27","unlink excludes current target but preserves history",[detached.copies.APPLIED,detached.history], [undefined,newer.state.history]);
 add("A28","late old binding cannot resurrect",apply(detached,{...o,order:6}).status,"NO_APPLY");
 const relink=C(detached);relink.links[base.target]={...link,token:U(811),proof_ref:U(812),order:7};add("A29","old binding remains blocked after relink",apply(relink,{...o,order:8}).status,"NO_APPLY");
 const re=apply(relink,{...o,token:U(811),binding_proof:U(812),id:U(813),order:8,value:"재연결 확인"});add("A30","new binding new confirmation",v(re.state),{verdict:"PRESENT",value:"재연결 확인"});
 add("A31","transaction model failure before commit",apply(a.state,{...o,id:U(814),order:4,value:"new"},true),{status:"ROLLBACK",state:a.state});
 const missing=C(a.state);missing.history=[];add("A32","missing retained anchor blocks unsafe overwrite",apply(missing,{...o,id:U(815),order:5}).status,"HOLD_ANCHOR_MISSING_OR_INCONSISTENT");
 const wrong=C(a.state);wrong.copies.APPLIED.targets[base.target].facts[o.path][o.field].value="incorrect";add("A33","inconsistent value anchor blocks",apply(wrong,{...o,id:U(816),order:5}).status,"HOLD_ANCHOR_MISSING_OR_INCONSISTENT");
 const other={...empty,lesson:"L2",links:{[base.target]:{...link,lesson:"L2",token:U(817),proof_ref:U(818)}}};const share=apply(other,{...o,lesson:"L2",token:U(817),binding_proof:U(818),id:U(819),value:"다른 레슨 확인값"});add("A34","same external target independent lesson values",[v(a.state),v(share.state)],[v(a.state),{verdict:"PRESENT",value:"다른 레슨 확인값"}]);add("A35","no cross-lesson automatic sync",apply(other,o).status,"NO_APPLY");
 // Additional target under same lesson. Synthetic identity/binding qualification is assumed.
 const two=C(a.state);two.links["T2"]={...link,target:"T2",token:U(820),proof_ref:U(821)};const second=apply(two,{...o,target:"T2",token:U(820),binding_proof:U(821),id:U(822),value:"target 2"});
 add("A36","another target update preserves first target",v(second.state),v(a.state));
 // Original fixture remains exactly as stored, and guard still evaluates it under its original selected mock scope.
 const fixtureBefore=C(fixture);add("F01","original selected mock fixture guard",oldGuard(fixture).length,0);
 const oldFacts=fixture.rows.lessons[0].copies.APPLIED.targets[t.target_id].facts;
 function migrationCheck(f){const errors=oldGuard(f);if(errors.length)return "HOLD_OLD_GUARD";const row=f.rows.lessons[0],tar=f.rows.external_targets[0],facts=row.copies.APPLIED.targets[tar.target_id].facts;for(const [p,fields] of Object.entries(facts))for(const [k,x] of Object.entries(fields)){
  if(x.last_observation&&!f.rows.history.some(h=>h.record_id===x.last_observation.evidence_id))return "HOLD_OBSERVATION_REF";
  if(x.last_confirmed){const h=f.rows.history.find(h=>h.record_id===x.last_confirmed.evidence_id);if(!h)return "HOLD_OBSERVATION_REF";const b=f.rows.history.find(b=>b.record_kind==="BINDING"&&b.scope.lesson_id===row.lesson_id&&b.scope.target_id===tar.target_id&&b.facts.binding_token===tar.binding_token&&b.facts.link_state==="LINKED"&&Date.parse(b.occurred_at)<=Date.parse(h.occurred_at));const m=f.rows.history.find(m=>m.record_kind==="MUTATION"&&m.facts.action==="APPLY_OBSERVATION"&&m.facts.verdict==="COMMITTED"&&m.scope.lesson_id===row.lesson_id&&m.scope.target_id===tar.target_id&&m.scope.binding_token===tar.binding_token&&m.proof_ids.includes(h.record_id)&&b&&m.proof_ids.includes(b.record_id));if(!b||!m)return "HOLD_MISSING_HISTORICAL_BINDING_OR_APPLICATION_ANCHOR"}
 }return "CANDIDATE_ONLY"}
 add("F02","original lacks binding-at-observation and committed application anchor; no inferred migration",migrationCheck(fixture),"HOLD_MISSING_HISTORICAL_BINDING_OR_APPLICATION_ANCHOR");
 add("F03","source fixture unchanged",eq(fixture,fixtureBefore),true);
 add("F04","existing old observation retained as proof reference",a.state.history[0].proof_ids[0],oldFacts[o.path][o.field].last_confirmed.evidence_id);
 add("F05","history not duplicated in APPLIED fact keys",Object.keys(v(a.state)).sort(),["value","verdict"]);
 return res;
}
const checks=run(JSON.parse(rd('r02-nine-fixture.json')),oldGuard);console.log(JSON.stringify({total:checks.length,passed:checks.filter(x=>x.pass).length,results:checks},null,2));if(checks.some(x=>!x.pass))process.exitCode=1;
